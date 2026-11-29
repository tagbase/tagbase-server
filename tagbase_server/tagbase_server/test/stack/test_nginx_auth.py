# coding: utf-8

"""Nginx Basic Auth + TLS proxy stack tests.

Requires: docker compose -f docker-compose.test.yml --profile stack up -d
Env (defaults match compose file):
  TAGBASE_STACK_BASE=https://localhost:443
  TAGBASE_STACK_USER=testuser
  TAGBASE_STACK_PASS=testpass
"""

import os
import re

import httpx
import pytest

from tagbase_server.test.helpers import API_PREFIX

pytestmark = pytest.mark.stack

# The Swagger UI template renders `url: "<spec>"` in its init block.
_UI_SPEC_URL = re.compile(r'url:\s*"([^"]+)"')


def _base():
    return os.getenv("TAGBASE_STACK_BASE", "https://localhost:443").rstrip("/")


def _auth():
    return (
        os.getenv("TAGBASE_STACK_USER", "testuser"),
        os.getenv("TAGBASE_STACK_PASS", "testpass"),
    )


def _stack_up():
    try:
        with httpx.Client(verify=False, timeout=2.0) as client:
            client.get(_base() + "/", auth=_auth())
        return True
    except Exception:
        return False


@pytest.fixture(scope="module", autouse=True)
def require_stack():
    if not _stack_up():
        pytest.skip(
            "nginx stack not reachable; start docker-compose.test.yml --profile stack"
        )


def test_unauthenticated_api_returns_401():
    with httpx.Client(verify=False, timeout=10.0) as client:
        response = client.get(_base() + f"{API_PREFIX}/tags")
    assert response.status_code == 401
    assert "Basic" in response.headers.get("WWW-Authenticate", "")


def test_wrong_password_returns_401():
    with httpx.Client(verify=False, timeout=10.0) as client:
        response = client.get(
            _base() + f"{API_PREFIX}/tags",
            auth=(_auth()[0], "wrong-password"),
        )
    assert response.status_code == 401


def test_valid_basic_auth_proxies_tags_api():
    with httpx.Client(verify=False, timeout=30.0) as client:
        response = client.get(_base() + f"{API_PREFIX}/tags", auth=_auth())
    assert response.status_code == 200
    body = response.json()
    assert "count" in body
    assert "tags" in body


def test_http_port_redirects_to_https():
    with httpx.Client(verify=False, timeout=10.0, follow_redirects=False) as client:
        response = client.get(f"http://localhost:80{API_PREFIX}/tags")
    assert response.status_code in (301, 302)
    location = response.headers.get("Location", "")
    assert location.startswith("https://")


def test_docs_without_auth_returns_401():
    with httpx.Client(verify=False, timeout=10.0) as client:
        response = client.get(_base() + "/docs")
    assert response.status_code == 401


def test_docs_serves_ui_that_loads_the_proxied_spec():
    """The deployed /docs proxy must expose both the UI and the spec it loads."""
    with httpx.Client(
        verify=False, timeout=30.0, follow_redirects=True, auth=_auth()
    ) as client:
        docs = client.get(_base() + "/docs")
        assert docs.status_code == 200, docs.text[:200]
        assert "text/html" in docs.headers.get("content-type", "")
        assert "raw.githubusercontent.com" not in docs.text

        match = _UI_SPEC_URL.search(docs.text)
        assert match, "Swagger UI page did not advertise a spec URL"
        spec_url = match.group(1)
        assert spec_url == f"{API_PREFIX}/openapi.json"

        spec = client.get(_base() + spec_url)
        assert spec.status_code == 200, spec.text[:200]
        assert "application/json" in spec.headers.get("content-type", "")
        body = spec.json()
        assert body["openapi"].startswith("3.")
        assert body["servers"][0]["url"] == API_PREFIX


def test_grafana_health_with_basic_auth_does_not_rechallenge():
    """Nginx Basic Auth must not be forwarded to Grafana (no upstream 401)."""
    with httpx.Client(verify=False, timeout=10.0) as client:
        response = client.get(_base() + "/grafana/api/health", auth=_auth())
    if response.status_code in (502, 503, 504):
        pytest.skip("Grafana not reachable; start with --profile observability")
    assert (
        response.status_code == 200
    ), f"expected 200 from Grafana health, got {response.status_code}: {response.text[:200]}"
    assert "invalid username or password" not in response.text.lower()
