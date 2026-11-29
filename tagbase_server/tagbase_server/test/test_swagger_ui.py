# coding: utf-8

"""Swagger UI must document the spec this server actually serves.

The UI used to load ``raw.githubusercontent.com/.../openapi.yaml``, which could
show a spec from ``main`` that differed from the running version and failed
when GitHub was unreachable. Connexion serves the loaded spec at
``{base_path}/openapi.json``; the UI now uses that URL. These tests follow the
advertised URL back through the app so the two cannot drift apart again.
"""

import logging
import re

from connexion import FlaskApp
from connexion.options import SwaggerUIOptions

from tagbase_server import encoder
from tagbase_server.__main__ import swagger_ui_options as production_ui_options
from tagbase_server.problem import register_problem_handlers
from tagbase_server.test.conftest import OPENAPI_DIR
from tagbase_server.test.helpers import API_PREFIX
from tagbase_server.upload_stream import UploadGuardMiddleware

SPEC_URL = f"{API_PREFIX}/openapi.json"
UI_URL = f"{API_PREFIX}/ui/"

# The Swagger UI template renders `url: "<spec>"` in its init block.
_UI_SPEC_URL = re.compile(r'url:\s*"([^"]+)"')


def _create_app(options=None):
    logging.getLogger("connexion.operation").setLevel("ERROR")
    if options is None:
        options = SwaggerUIOptions(swagger_ui=True, swagger_ui_path="/ui")
    app = FlaskApp(
        __name__,
        specification_dir=str(OPENAPI_DIR),
        swagger_ui_options=options,
        jsonifier=encoder.create_jsonifier(),
    )
    app.add_middleware(UploadGuardMiddleware)
    app.add_api("openapi.yaml", pythonic_params=True, strict_validation=True)
    register_problem_handlers(app.app)
    return app


def test_production_swagger_ui_does_not_override_the_spec_url():
    """Guards against reintroducing an external or stale spec URL."""
    assert not production_ui_options.swagger_ui_config.get("url")


def test_swagger_ui_loads_the_spec_served_by_the_app():
    with _create_app(production_ui_options).test_client() as client:
        ui = client.get(UI_URL)
        assert ui.status_code == 200, ui.text
        assert ui.headers["content-type"].startswith("text/html")
        assert "raw.githubusercontent.com" not in ui.text

        match = _UI_SPEC_URL.search(ui.text)
        assert match, "Swagger UI template did not advertise a spec URL"
        advertised = match.group(1)
        assert advertised == SPEC_URL

        # Follow the URL the browser fetches: it must be the same document
        # Connexion serves and routes this app against.
        served = client.get(advertised)
        assert served.status_code == 200, served.text
        assert served.headers["content-type"].startswith("application/json")
        spec = served.json()
        assert spec["openapi"].startswith("3.")
        assert spec["servers"][0]["url"] == API_PREFIX
        assert spec == client.get(SPEC_URL).json()
