"""Stop a running ingest job on request.

DELETE /ingest/jobs/{job_id} only records the request on the job row. The
worker watches for it in a thread, marks the job's token, and cancels the query
running on the ingest connection. The ingest code calls check_cancelled()
between phases.

Outside a watched job, such as synchronous ingest, these calls do nothing.
"""

from __future__ import annotations

import logging
import threading
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from typing import Any

from opentelemetry.instrumentation.utils import suppress_instrumentation

from tagbase_server.ingest_log import current_job_id

logger = logging.getLogger(__name__)

POLL_SECONDS = 2.0


class JobCancelled(Exception):
    """The running ingest job was cancelled on request."""

    def __init__(self) -> None:
        super().__init__("cancelled")
        # Totals for the members loaded before the cancel, set by the worker.
        self.summary: dict[str, Any] | None = None


class CancelToken:
    """Whether one job must stop, and the connection whose query to cancel."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._cancelled = threading.Event()
        self._connection = None

    @property
    def cancelled(self) -> bool:
        return self._cancelled.is_set()

    def cancel(self) -> None:
        """Mark the job and cancel its running query. Safe to call repeatedly."""
        with self._lock:
            self._cancelled.set()
            if self._connection is None:
                return
            try:
                self._connection.cancel()
            except Exception:
                logger.warning("Could not cancel the running query", exc_info=True)

    def set_connection(self, connection) -> None:
        with self._lock:
            self._connection = connection


_current_token: ContextVar[CancelToken | None] = ContextVar(
    "ingest_cancel_token", default=None
)


def check_cancelled() -> None:
    """Raise JobCancelled when the job running in this context must stop."""
    token = _current_token.get()
    if token is not None and token.cancelled:
        raise JobCancelled()


@contextmanager
def cancellable(connection) -> Iterator[None]:
    """Let a cancel interrupt queries on connection while the block runs."""
    token = _current_token.get()
    if token is None:
        yield
        return
    token.set_connection(connection)
    try:
        yield
    finally:
        token.set_connection(None)


def _watch(
    token: CancelToken,
    job_id: str,
    is_requested: Callable[[str], bool],
    stop: threading.Event,
    interval: float,
) -> None:
    # A new thread starts with an empty context, so the job id is set here.
    current_job_id.set(job_id)
    # A span for every poll would bury the job's own traces.
    with suppress_instrumentation():
        while not stop.wait(interval):
            if not token.cancelled:
                try:
                    if not is_requested(job_id):
                        continue
                except Exception:
                    logger.warning(
                        "Could not read the cancel request of ingest job %s",
                        job_id,
                        exc_info=True,
                    )
                    continue
                logger.info("Cancel requested for ingest job %s", job_id)
            # Repeated until the job stops: a cancel that arrives between two
            # queries does not interrupt the next one.
            token.cancel()


@contextmanager
def watch_for_cancel(
    job_id: str,
    is_requested: Callable[[str], bool],
    interval: float | None = None,
) -> Iterator[CancelToken]:
    """Watch for a cancel of job_id while the block runs the job."""
    token = CancelToken()
    stop = threading.Event()
    watcher = threading.Thread(
        target=_watch,
        args=(
            token,
            job_id,
            is_requested,
            stop,
            POLL_SECONDS if interval is None else interval,
        ),
        name="ingest-cancel-watcher",
        daemon=True,
    )
    reset_token = _current_token.set(token)
    watcher.start()
    try:
        yield token
    finally:
        stop.set()
        watcher.join(timeout=5)
        _current_token.reset(reset_token)
