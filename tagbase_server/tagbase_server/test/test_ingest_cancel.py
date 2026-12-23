# coding: utf-8

"""Cancelling ingest jobs (no Postgres).

The database side is covered in test/integration/test_ingest_cancel_db.py.
"""

import threading
import time
from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

import psycopg2
import pytest

from tagbase_server import ingest_cancel
from tagbase_server.archives import PreparedIngest
from tagbase_server.ingest_cancel import (
    JobCancelled,
    cancellable,
    check_cancelled,
    watch_for_cancel,
)
from tagbase_server.ingest_jobs import (
    finish_job,
    public_job,
    recover_stale_jobs,
    request_cancel,
    stale_cancellations,
    stale_failures,
)
from tagbase_server.ingest_worker import process_next
from tagbase_server.test.helpers import API_PREFIX
from tagbase_server.utils import processing_utils as pu

JOB_ID = "33333333-3333-3333-3333-333333333333"
NOW = datetime(2026, 12, 1, 12, 0, 0, tzinfo=timezone.utc)
_PU = "tagbase_server.utils.processing_utils"


def _row(status, **extra):
    row = {
        "id": JOB_ID,
        "status": status,
        "source_path": "/tmp/no-such-upload",
        "files_done": 0,
        "files_total": None,
        "error": None,
        "cancel_requested_at": None,
    }
    row.update(extra)
    return row


def _mock_connection(mock_connect):
    conn = MagicMock()
    mock_connect.return_value = conn
    conn.__enter__.return_value = conn
    cur = MagicMock()
    conn.cursor.return_value.__enter__.return_value = cur
    return conn, cur


def _statements(cur):
    return " ".join(call.args[0] for call in cur.execute.call_args_list)


def _watched():
    """A job context whose watcher never polls; the test cancels the token."""
    return watch_for_cancel(JOB_ID, lambda _job_id: False, interval=60)


def _delete(client):
    return client.delete(
        f"{API_PREFIX}/ingest/jobs/{JOB_ID}",
        headers={"Accept": "application/json, application/problem+json"},
    )


@pytest.mark.parametrize("status,code", [("cancelled", 200), ("running", 202)])
def test_delete_returns_the_job(client, status, code):
    job = {"id": JOB_ID, "status": status, "files_done": 0}
    with patch(
        "tagbase_server.controllers.ingest_controller.request_cancel",
        return_value=job,
    ):
        response = _delete(client)

    assert response.status_code == code, response.content
    assert response.json() == job


@pytest.mark.parametrize("status", ["succeeded", "failed"])
def test_delete_of_a_finished_job_is_a_conflict(client, status):
    job = {"id": JOB_ID, "status": status, "files_done": 1}
    with patch(
        "tagbase_server.controllers.ingest_controller.request_cancel",
        return_value=job,
    ):
        response = _delete(client)

    assert response.status_code == 409
    assert response.headers["content-type"].startswith("application/problem+json")
    assert status in response.json()["detail"]


def test_delete_of_an_unknown_job_is_not_found(client):
    with patch(
        "tagbase_server.controllers.ingest_controller.request_cancel",
        return_value=None,
    ):
        response = _delete(client)

    assert response.status_code == 404
    assert response.headers["content-type"].startswith("application/problem+json")


@patch("tagbase_server.ingest_jobs.connect")
def test_cancelling_a_queued_job_deletes_its_upload(mock_connect, tmp_path):
    staged = tmp_path / "upload.txt"
    staged.write_text("etuff", encoding="utf-8")
    _conn, cur = _mock_connection(mock_connect)
    cur.fetchone.side_effect = [
        _row("queued", source_path=str(staged)),
        _row("cancelled", source_path=str(staged)),
    ]

    job = request_cancel(JOB_ID)

    assert job["status"] == "cancelled"
    assert "FOR UPDATE" in _statements(cur)
    assert not staged.exists()


@patch("tagbase_server.ingest_jobs.connect")
def test_cancelling_a_running_job_only_records_the_request(mock_connect, tmp_path):
    staged = tmp_path / "upload.txt"
    staged.write_text("etuff", encoding="utf-8")
    _conn, cur = _mock_connection(mock_connect)
    cur.fetchone.side_effect = [
        _row("running", source_path=str(staged)),
        _row("running", source_path=str(staged), cancel_requested_at=NOW),
    ]

    job = request_cancel(JOB_ID)

    assert job["status"] == "running"
    assert job["cancel_requested_at"] == "2026-12-01T12:00:00.000+00:00"
    assert "cancel_requested_at = now()" in _statements(cur)
    assert staged.exists()


@pytest.mark.parametrize(
    "row",
    [
        _row("running", cancel_requested_at=NOW),
        _row("succeeded"),
        _row("failed"),
        _row("cancelled"),
    ],
    ids=["already-requested", "succeeded", "failed", "cancelled"],
)
@patch("tagbase_server.ingest_jobs.connect")
def test_a_repeated_or_late_cancel_changes_nothing(mock_connect, row):
    _conn, cur = _mock_connection(mock_connect)
    cur.fetchone.return_value = row

    job = request_cancel(JOB_ID)

    assert job["status"] == row["status"]
    assert "UPDATE ingest_job" not in _statements(cur)


@patch("tagbase_server.ingest_jobs.connect")
def test_cancelling_an_unknown_job_returns_none(mock_connect):
    _conn, cur = _mock_connection(mock_connect)
    cur.fetchone.return_value = None

    assert request_cancel(JOB_ID) is None


@patch("tagbase_server.ingest_jobs.connect")
def test_finishing_cannot_overwrite_a_job_that_is_not_running(mock_connect):
    _conn, cur = _mock_connection(mock_connect)

    finish_job(JOB_ID, status="succeeded", error=None)

    assert "WHERE id = %s AND status = 'running'" in _statements(cur)


def test_public_job_omits_an_absent_cancel_request():
    assert "cancel_requested_at" not in public_job(_row("running"))


def test_a_restart_cancels_a_job_with_a_pending_cancel():
    jobs = [
        {"id": "a", "status": "running", "cancel_requested_at": NOW},
        {"id": "b", "status": "running", "cancel_requested_at": None},
    ]

    assert [job["id"] for job in stale_cancellations(jobs)] == ["a"]
    assert [job_id for job_id, _error in stale_failures(jobs, lambda _p: True)] == ["b"]


@patch("tagbase_server.ingest_jobs.connect")
def test_recovery_deletes_the_upload_of_a_cancelled_job(mock_connect, tmp_path):
    staged = tmp_path / "upload.txt"
    staged.write_text("etuff", encoding="utf-8")
    _conn, cur = _mock_connection(mock_connect)
    cur.fetchall.return_value = [
        _row("running", source_path=str(staged), cancel_requested_at=NOW)
    ]

    recover_stale_jobs()

    assert "status = 'cancelled'" in _statements(cur)
    assert "status = 'failed'" not in _statements(cur)
    assert not staged.exists()


def test_calls_do_nothing_outside_a_watched_job():
    conn = MagicMock()

    check_cancelled()
    with cancellable(conn):
        check_cancelled()

    conn.cancel.assert_not_called()


def test_a_cancel_interrupts_only_the_registered_connection():
    conn = MagicMock()
    with _watched() as token:
        with cancellable(conn):
            token.cancel()
            token.cancel()
        token.cancel()
        with pytest.raises(JobCancelled):
            check_cancelled()

    assert conn.cancel.call_count == 2
    check_cancelled()


def test_a_failed_query_cancel_does_not_escape():
    conn = MagicMock()
    conn.cancel.side_effect = psycopg2.OperationalError("gone")
    with _watched() as token, cancellable(conn):
        token.cancel()
        assert token.cancelled


def test_the_watcher_survives_errors_and_keeps_cancelling():
    answers = iter([psycopg2.OperationalError("db down"), False, True])
    cancelled_twice = threading.Event()
    conn = MagicMock()
    conn.cancel.side_effect = lambda: conn.cancel.call_count >= 2 and (
        cancelled_twice.set()
    )

    def _is_requested(_job_id):
        answer = next(answers)
        if isinstance(answer, Exception):
            raise answer
        return answer

    with watch_for_cancel(JOB_ID, _is_requested, interval=0.01) as token:
        with cancellable(conn):
            assert cancelled_twice.wait(2)

    assert token.cancelled
    assert not [t for t in threading.enumerate() if t.name == "ingest-cancel-watcher"]


def test_the_watcher_stops_with_the_job():
    polls = []
    with watch_for_cancel(JOB_ID, polls.append, interval=0.01):
        time.sleep(0.05)
    seen = len(polls)
    time.sleep(0.05)

    assert seen and len(polls) == seen


def _run_worker(member_names, ingest):
    """Run one job through process_next and return the finish_job mock."""
    job = {"id": JOB_ID, "source_path": "/tmp/no-such.zip", "filename": "a.zip"}
    prepared = PreparedIngest(
        files=[f"/tmp/{name}" for name in member_names],
        workspace=None,
        names=list(member_names),
    )
    with (
        patch("tagbase_server.ingest_worker.claim_next_job", return_value=job),
        patch("tagbase_server.ingest_worker.materialize", return_value=prepared),
        patch("tagbase_server.ingest_worker.process_etuff_file", side_effect=ingest),
        patch("tagbase_server.ingest_worker.set_progress"),
        patch("tagbase_server.ingest_worker.set_stage"),
        patch("tagbase_server.ingest_worker.finish_job") as finish,
    ):
        assert process_next() is True
    return finish


def _cancel_this_job():
    ingest_cancel._current_token.get().cancel()


def test_a_cancel_during_the_second_member_keeps_the_first():
    def _ingest(*_args, submission_name=None, stats=None, **_kwargs):
        if submission_name == "b.txt":
            _cancel_this_job()
            check_cancelled()
        stats.update(outcome="ingested", skipped_lines=1)

    finish = _run_worker(["a.txt", "b.txt", "c.txt"], _ingest)

    assert finish.call_args.kwargs["status"] == "cancelled"
    assert finish.call_args.kwargs["error"] is None
    summary = finish.call_args.kwargs["summary"]
    assert (summary["files"], summary["loaded"], summary["skipped_lines"]) == (3, 1, 1)


def test_a_cancel_between_members_starts_no_more():
    seen = []

    def _ingest(*_args, submission_name=None, stats=None, **_kwargs):
        seen.append(submission_name)
        stats.update(outcome="ingested")
        _cancel_this_job()

    finish = _run_worker(["a.txt", "b.txt"], _ingest)

    assert seen == ["a.txt"]
    assert finish.call_args.kwargs["status"] == "cancelled"
    assert finish.call_args.kwargs["summary"]["loaded"] == 1


def test_a_cancel_after_the_last_member_succeeds():
    def _ingest(*_args, stats=None, **_kwargs):
        stats.update(outcome="ingested")
        _cancel_this_job()

    finish = _run_worker(["a.txt"], _ingest)

    assert finish.call_args.kwargs["status"] == "succeeded"


def test_a_real_error_during_a_pending_cancel_still_fails():
    def _ingest(*_args, **_kwargs):
        _cancel_this_job()
        raise RuntimeError("bad member")

    finish = _run_worker(["a.txt"], _ingest)

    assert finish.call_args.kwargs == {"status": "failed", "error": "bad member"}


def test_building_rows_stops_for_a_cancel():
    with _watched() as token:
        token.cancel()
        with pytest.raises(JobCancelled):
            pu._build_proc_observations(
                MagicMock(), MagicMock(), ["x"], "f.txt", 3, 2, {}
            )


def _cur_cancelled_at_call(token):
    cur = MagicMock()

    def _execute(sql, _params=None):
        if sql.startswith("CALL"):
            if token is not None:
                token.cancel()
            raise psycopg2.errors.QueryCanceled("canceling statement")

    cur.execute.side_effect = _execute
    return cur


def test_a_cancelled_procedure_raises_job_cancelled():
    conn = MagicMock(notices=[])
    with _watched() as token:
        with pytest.raises(JobCancelled):
            pu._migrate_proc_observations(
                _cur_cancelled_at_call(token), conn, MagicMock(), 7, False
            )

    conn.rollback.assert_called_once()


def test_a_statement_timeout_is_still_a_migration_failure():
    conn = MagicMock(notices=[])
    with _watched():
        result = pu._migrate_proc_observations(
            _cur_cancelled_at_call(None), conn, MagicMock(), 7, False
        )

    assert result is False


def _process_with(**patches):
    """Run process_etuff_file with the database work replaced."""
    defaults = {
        "detect_duplicate_file": MagicMock(return_value=False),
        "get_dataset_id": MagicMock(return_value=1),
        "get_tag_id": MagicMock(return_value=2),
        "get_submission_id": MagicMock(return_value=3),
        "process_global_attributes_metadata": MagicMock(return_value=[]),
        "is_only_metadata_change": MagicMock(return_value=True),
        "update_submission_metadata": MagicMock(),
        "get_dataset_properties": MagicMock(
            return_value=("i", "s", "p", "pl", 0, ["line"], [":a = 1"], 0)
        ),
        "_compute_submission_hashes": MagicMock(return_value=("c", "m", "f")),
    }
    defaults.update(patches)
    with patch(f"{_PU}.connect") as connect:
        conn, _cur = _mock_connection(connect)
        conn.__exit__.return_value = False
        with patch.multiple(_PU, **defaults):
            try:
                pu.process_etuff_file("f.txt", count_request=False)
            finally:
                conn.close.assert_called_once()


def test_a_cancel_swallowed_by_a_metadata_update_still_cancels():
    with _watched() as token:
        with pytest.raises(JobCancelled):
            _process_with(
                update_submission_metadata=MagicMock(
                    side_effect=lambda *_args: token.cancel()
                )
            )


def test_a_cancelled_query_in_persist_raises_job_cancelled():
    with _watched() as token:

        def _cancelled(*_args):
            token.cancel()
            raise psycopg2.errors.QueryCanceled("canceling statement")

        with (
            patch(f"{_PU}.record_db_error") as db_error,
            pytest.raises(JobCancelled),
        ):
            _process_with(get_dataset_id=MagicMock(side_effect=_cancelled))

    db_error.assert_not_called()
