# coding: utf-8

"""Cancelling ingest jobs against Postgres, including the queue continuing."""

import threading
import time
import uuid
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path

import psycopg2
import pytest
import yaml

from tagbase_server import ingest_cancel
from tagbase_server.ingest_jobs import (
    claim_next_job,
    enqueue_job,
    fetch_job,
    recover_stale_jobs,
    request_cancel,
)
from tagbase_server.ingest_worker import process_available
from tagbase_server.test.helpers import API_PREFIX, ETUFF_FIXTURE, response_json
from tagbase_server.utils import processing_utils as pu

pytestmark = pytest.mark.integration

_REPO = Path(__file__).resolve().parents[4]
_HEADERS = {"Accept": "application/json, application/problem+json"}
_WAIT_SECONDS = 120


@pytest.fixture(autouse=True)
def fast_cancel_polls(monkeypatch):
    monkeypatch.setattr(ingest_cancel, "POLL_SECONDS", 0.05)


def _etuff(ptt):
    """The minimal fixture for another tag and depth.

    Identical data rows count as a metadata-only change, even across tags.
    """
    fixture = ETUFF_FIXTURE.read_text(encoding="utf-8")
    return fixture.replace("117464", str(ptt)).replace("12.5", f"{ptt % 1000}.5")


def _enqueue(path, content):
    path.write_text(content, encoding="utf-8")
    return enqueue_job(
        source_path=str(path), filename=path.name, version=None, notes=None
    )


def _delete(client, job_id):
    return client.delete(f"{API_PREFIX}/ingest/jobs/{job_id}", headers=_HEADERS)


def _count(db_conn, table):
    with db_conn.cursor() as cur:
        cur.execute(f"SELECT count(*) FROM {table}")  # noqa: S608
        return cur.fetchone()[0]


def _wait_until(condition, what):
    deadline = time.monotonic() + _WAIT_SECONDS
    while time.monotonic() < deadline:
        value = condition()
        if value:
            return value
        time.sleep(0.05)
    raise AssertionError(f"timed out waiting for {what}")


def _status(job_id):
    return fetch_job(job_id)["status"]


def _blocked_statement(db_conn):
    with db_conn.cursor() as cur:
        cur.execute("""
            SELECT upper(split_part(query, ' ', 1))
            FROM pg_stat_activity
            WHERE datname = current_database() AND wait_event_type = 'Lock'
              AND (query ILIKE 'copy%' OR query ILIKE 'call%')
            """)
        row = cur.fetchone()
    return row[0] if row else None


def _lock_table(postgres_env, table):
    """A second session that blocks the worker when it reaches table."""
    conn = psycopg2.connect(**postgres_env)
    with conn.cursor() as cur:
        cur.execute(f"LOCK TABLE {table} IN ACCESS EXCLUSIVE MODE")
    return conn


def _index_names(db_conn):
    with db_conn.cursor() as cur:
        cur.execute(
            "SELECT indexname FROM pg_indexes WHERE tablename = 'data_time_series'"
        )
        return {row[0] for row in cur.fetchall()}


def _pause_before_csv(monkeypatch, on_call):
    """Hold the given build of the COPY buffer until that job's cancel is seen."""
    original = pu._dataframe_to_buffer
    reached = threading.Event()
    calls = []

    def _paused(*args):
        calls.append(1)
        if len(calls) == on_call:
            reached.set()
            token = ingest_cancel._current_token.get()
            _wait_until(lambda: token.cancelled, "the watcher to see the cancel")
        return original(*args)

    monkeypatch.setattr(pu, "_dataframe_to_buffer", _paused)
    return reached


def test_cancelling_a_queued_job_leaves_no_staged_file(client, clean_db, etuff_bytes):
    accepted = response_json(
        client.post(
            f"{API_PREFIX}/ingest/jobs",
            params={"filename": "queued.txt"},
            headers={"Accept": "application/json", "Content-Type": "text/plain"},
            content=etuff_bytes,
        )
    )
    job_id = accepted["id"]
    with clean_db.cursor() as cur:
        cur.execute("SELECT source_path FROM ingest_job WHERE id = %s", (job_id,))
        staged = Path(cur.fetchone()[0])
    assert staged.is_file()

    response = _delete(client, job_id)

    assert response.status_code == 200, response.content
    assert response_json(response)["status"] == "cancelled"
    assert not staged.exists()
    assert _status(job_id) == "cancelled"
    assert _delete(client, job_id).status_code == 200
    assert process_available() == 0
    assert _count(clean_db, "submission") == 0


def test_cancel_of_a_finished_or_unknown_job(client, clean_db, tmp_path):
    job_id = _enqueue(tmp_path / "done.txt", _etuff(117464))
    process_available()

    assert _delete(client, job_id).status_code == 409
    assert _delete(client, str(uuid.uuid4())).status_code == 404


def test_cancel_during_a_python_phase_then_the_queue_continues(
    client, clean_db, tmp_path, monkeypatch
):
    reached = _pause_before_csv(monkeypatch, on_call=1)
    first = _enqueue(tmp_path / "first.txt", _etuff(200001))
    second = _enqueue(tmp_path / "second.txt", _etuff(200002))

    with ThreadPoolExecutor(max_workers=1) as pool:
        worker = pool.submit(process_available)
        assert reached.wait(_WAIT_SECONDS)
        response = _delete(client, first)
        assert response.status_code == 202, response.content
        assert response_json(response)["cancel_requested_at"]
        assert worker.result(timeout=_WAIT_SECONDS) == 2

    assert _status(first) == "cancelled"
    assert _status(second) == "succeeded"
    assert _count(clean_db, "submission") == 1
    assert _count(clean_db, "dataset") == 1
    assert not (tmp_path / "first.txt").exists()


@pytest.mark.parametrize(
    "locked_table,statement",
    [("proc_observations", "COPY"), ("data_time_series", "CALL")],
)
def test_cancel_interrupts_a_blocked_statement_then_the_queue_continues(
    client, clean_db, postgres_env, tmp_path, locked_table, statement
):
    first = _enqueue(tmp_path / "first.txt", _etuff(200003))
    second = _enqueue(tmp_path / "second.txt", _etuff(200004))
    locker = _lock_table(postgres_env, locked_table)

    with ThreadPoolExecutor(max_workers=1) as pool:
        worker = pool.submit(process_available)
        try:
            assert (
                _wait_until(lambda: _blocked_statement(clean_db), "a blocked query")
                == statement
            )
            assert _delete(client, first).status_code == 202
            _wait_until(lambda: _status(first) == "cancelled", "the cancel")
        finally:
            locker.close()
        assert worker.result(timeout=_WAIT_SECONDS) == 2

    assert _status(second) == "succeeded"
    assert _count(clean_db, "submission") == 1
    assert _count(clean_db, "proc_observations") == 0


def _large_etuff(timestamps):
    """Enough time-series rows for the procedure to drop and rebuild indexes."""
    header = [
        line for line in _etuff(200005).splitlines() if line.startswith(("//", ":"))
    ]
    start = datetime(2013, 1, 1)
    names = ("depth", "temperature", "light", "internal temperature", "datetime")
    rows = []
    for offset in range(timestamps):
        stamp = (start + timedelta(seconds=offset)).strftime("%Y-%m-%d %H:%M:%S")
        rows.extend(f"{stamp},{n},1.5,{name},unit" for n, name in enumerate(names))
    return "\n".join(header + rows) + "\n"


def test_cancel_after_the_index_drop_keeps_both_indexes(
    client, clean_db, postgres_env, tmp_path
):
    indexes = _index_names(clean_db)
    assert {
        "data_time_series_date_time_index",
        "data_time_series_pos_date_time_index",
    } <= indexes
    first = _enqueue(tmp_path / "large.txt", _large_etuff(200_000))
    second = _enqueue(tmp_path / "small.txt", _etuff(200006))
    # The procedure reaches data_position after the time-series insert.
    locker = _lock_table(postgres_env, "data_position")

    with ThreadPoolExecutor(max_workers=1) as pool:
        worker = pool.submit(process_available)
        try:
            _wait_until(
                lambda: _blocked_statement(clean_db) == "CALL", "the blocked CALL"
            )
            with clean_db.cursor() as cur:
                cur.execute("""
                    SELECT count(*) FROM pg_locks
                    WHERE relation = 'data_time_series'::regclass
                      AND mode = 'AccessExclusiveLock' AND granted
                    """)
                assert cur.fetchone()[0] == 1, "the indexes were not dropped"
            assert _delete(client, first).status_code == 202
            _wait_until(lambda: _status(first) == "cancelled", "the cancel")
        finally:
            locker.close()
        assert worker.result(timeout=_WAIT_SECONDS) == 2

    assert _status(second) == "succeeded"
    assert _index_names(clean_db) == indexes
    assert _count(clean_db, "submission") == 1
    # Only the small file's single depth row.
    assert _count(clean_db, "data_time_series") == 1


def test_cancelling_an_archive_keeps_the_members_already_loaded(
    client, clean_db, tmp_path, monkeypatch
):
    reached = _pause_before_csv(monkeypatch, on_call=2)
    archive = tmp_path / "two.zip"
    with zipfile.ZipFile(archive, "w") as bundle:
        bundle.writestr("a.txt", _etuff(200007))
        bundle.writestr("b.txt", _etuff(200008))
    job_id = enqueue_job(
        source_path=str(archive), filename="two.zip", version=None, notes=None
    )

    with ThreadPoolExecutor(max_workers=1) as pool:
        worker = pool.submit(process_available)
        assert reached.wait(_WAIT_SECONDS)
        assert _delete(client, job_id).status_code == 202
        worker.result(timeout=_WAIT_SECONDS)

    job = fetch_job(job_id)
    assert job["status"] == "cancelled"
    assert (job["files_done"], job["files_total"]) == (1, 2)
    assert (job["summary"]["files"], job["summary"]["loaded"]) == (2, 1)
    with clean_db.cursor() as cur:
        cur.execute("SELECT filename FROM submission")
        assert [row[0] for row in cur.fetchall()] == ["a.txt"]


def test_a_restart_finishes_a_pending_cancel(clean_db, tmp_path):
    job_id = _enqueue(tmp_path / "stuck.txt", _etuff(200009))
    claim_next_job()
    assert request_cancel(job_id)["status"] == "running"

    recover_stale_jobs()

    assert _status(job_id) == "cancelled"
    assert not (tmp_path / "stuck.txt").exists()


@pytest.mark.parametrize(
    "compose", ["docker-compose.yml", "docker-compose.publish.yml"]
)
def test_db_migrate_upgrades_the_old_job_table_and_can_repeat(clean_db, compose):
    services = yaml.safe_load((_REPO / compose).read_text(encoding="utf-8"))
    migration = services["services"]["db-migrate"]["command"][-1]
    with clean_db.cursor() as cur:
        cur.execute("""
            ALTER TABLE ingest_job
              DROP COLUMN cancel_requested_at,
              DROP CONSTRAINT ingest_job_status_check,
              ADD CONSTRAINT ingest_job_status_check
                CHECK (status IN ('queued', 'running', 'succeeded', 'failed'))
            """)
        cur.execute(migration)
        cur.execute(migration)

    job_id = enqueue_job(
        source_path="/tmp/migrated.txt", filename="m.txt", version=None, notes=None
    )
    assert request_cancel(job_id)["status"] == "cancelled"
