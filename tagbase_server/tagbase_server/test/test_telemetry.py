"""Unit tests for OpenTelemetry enablement and bootstrap (no collector required)."""

import logging
from unittest import mock

import pytest
from opentelemetry.instrumentation.logging.handler import LoggingHandler
from opentelemetry.sdk.logs import LoggerProvider
from opentelemetry.sdk.logs.export import (
    InMemoryLogRecordExporter,
    SimpleLogRecordProcessor,
)
from opentelemetry.sdk.resources import Resource

from tagbase_server import telemetry


@pytest.fixture(autouse=True)
def _reset_telemetry_env(monkeypatch):
    telemetry.reset_telemetry_state_for_tests()
    monkeypatch.delenv("OTEL_EXPORTER_OTLP_ENDPOINT", raising=False)
    monkeypatch.delenv("OTEL_SDK_DISABLED", raising=False)
    monkeypatch.delenv("OTEL_SERVICE_NAME", raising=False)
    yield
    telemetry.reset_telemetry_state_for_tests()
    # Drop any mock handlers left on the root logger by setup_telemetry stubs.
    root = logging.getLogger()
    for handler in list(root.handlers):
        if isinstance(handler, mock.Mock):
            root.removeHandler(handler)


def test_telemetry_disabled_without_endpoint():
    assert telemetry.telemetry_enabled() is False
    assert telemetry.setup_telemetry() is False


def test_telemetry_disabled_when_sdk_flag_set(monkeypatch):
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4317")
    monkeypatch.setenv("OTEL_SDK_DISABLED", "true")
    assert telemetry.telemetry_enabled() is False


def test_telemetry_enabled_when_endpoint_set(monkeypatch):
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4317")
    assert telemetry.telemetry_enabled() is True


def test_record_rows_written_skips_non_positive():
    telemetry.record_rows_written(0)
    telemetry.record_rows_written(-1)
    assert telemetry._ingest_rows_written is None


def _stub_setup_dependencies(monkeypatch):
    """Keep setup_telemetry offline and free of global provider conflicts."""
    monkeypatch.setattr(telemetry.trace, "set_tracer_provider", mock.Mock())
    monkeypatch.setattr(telemetry.metrics, "set_meter_provider", mock.Mock())
    monkeypatch.setattr(telemetry, "Resource", mock.Mock())
    monkeypatch.setattr(telemetry, "TracerProvider", mock.Mock())
    monkeypatch.setattr(telemetry, "BatchSpanProcessor", mock.Mock())
    monkeypatch.setattr(telemetry, "OTLPSpanExporter", mock.Mock())
    monkeypatch.setattr(telemetry, "PeriodicExportingMetricReader", mock.Mock())
    monkeypatch.setattr(telemetry, "OTLPMetricExporter", mock.Mock())
    monkeypatch.setattr(telemetry, "MeterProvider", mock.Mock())
    monkeypatch.setattr(telemetry, "LoggerProvider", mock.Mock())
    monkeypatch.setattr(telemetry, "BatchLogRecordProcessor", mock.Mock())
    monkeypatch.setattr(telemetry, "OTLPLogExporter", mock.Mock())

    otel_handler = mock.Mock()
    otel_handler.level = logging.NOTSET
    monkeypatch.setattr(
        telemetry, "LoggingHandler", mock.Mock(return_value=otel_handler)
    )
    monkeypatch.setattr(
        telemetry,
        "LoggingInstrumentor",
        mock.Mock(return_value=mock.Mock()),
    )
    monkeypatch.setattr(
        telemetry,
        "Psycopg2Instrumentor",
        mock.Mock(return_value=mock.Mock()),
    )
    ensure_instruments = mock.Mock()
    monkeypatch.setattr(telemetry, "_ensure_instruments", ensure_instruments)
    return otel_handler, ensure_instruments


def test_setup_telemetry_initializes_and_is_idempotent(monkeypatch):
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4317")
    monkeypatch.setenv("OTEL_SERVICE_NAME", "   ")  # blank → default SERVICE_NAME
    _, ensure_instruments = _stub_setup_dependencies(monkeypatch)

    assert telemetry.setup_telemetry() is True
    assert telemetry.setup_telemetry() is True  # already initialized
    ensure_instruments.assert_called_once()


def test_setup_telemetry_instruments_flask_app(monkeypatch):
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4317")
    _stub_setup_dependencies(monkeypatch)

    flask_app = mock.Mock()
    flask_instrumentor = mock.Mock()
    with mock.patch(
        "opentelemetry.instrumentation.flask.FlaskInstrumentor",
        return_value=flask_instrumentor,
    ):
        assert telemetry.setup_telemetry(flask_app=flask_app) is True

    flask_instrumentor.instrument_app.assert_called_once_with(flask_app)


def test_setup_telemetry_exports_logs_once_with_code_attributes(monkeypatch):
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4317")
    _stub_setup_dependencies(monkeypatch)
    exporter = InMemoryLogRecordExporter()
    monkeypatch.setattr(telemetry, "Resource", Resource)
    monkeypatch.setattr(telemetry, "LoggerProvider", LoggerProvider)
    monkeypatch.setattr(telemetry, "LoggingHandler", LoggingHandler)
    monkeypatch.setattr(
        telemetry,
        "BatchLogRecordProcessor",
        lambda _exporter: SimpleLogRecordProcessor(exporter),
    )

    root = logging.getLogger()
    try:
        assert telemetry.setup_telemetry() is True
        logging.getLogger("tagbase_server.test").warning("exported %s", "once")
    finally:
        for handler in list(root.handlers):
            if isinstance(handler, LoggingHandler):
                root.removeHandler(handler)

    records = [
        item.log_record
        for item in exporter.get_finished_logs()
        if item.log_record.body == "exported once"
    ]
    assert len(records) == 1
    attributes = records[0].attributes
    assert attributes["code.file.path"] == __file__
    assert attributes["code.function.name"] == (
        "test_setup_telemetry_exports_logs_once_with_code_attributes"
    )
    assert attributes["code.line.number"] > 0

    # The instrumentor must not add its own exporting handler.
    telemetry.LoggingInstrumentor.return_value.instrument.assert_called_once_with(
        set_logging_format=True, enable_log_auto_instrumentation=False
    )


def test_record_helpers_use_instruments(monkeypatch):
    requests = mock.Mock()
    duration = mock.Mock()
    rows = mock.Mock()
    errors = mock.Mock()
    meter = mock.Mock()
    meter.create_counter.side_effect = [requests, rows, errors]
    meter.create_histogram.return_value = duration
    monkeypatch.setattr(telemetry, "get_meter", lambda: meter)

    telemetry.record_ingest_request("success", 0.01)
    requests.add.assert_called_once_with(1, {"outcome": "success"})
    duration.record.assert_called_once_with(0.01, {"outcome": "success"})

    telemetry.record_rows_written(3)
    rows.add.assert_called_once_with(3)

    telemetry.record_db_error("connect")
    errors.add.assert_called_once_with(1, {"operation": "connect"})
