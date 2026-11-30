import re
from io import StringIO

import pytest
from fastapi.testclient import TestClient

from app.errors import APIError
from app.main import app, request_log_handler


@pytest.fixture
def request_log_output(monkeypatch):
    stream = StringIO()
    monkeypatch.setattr(request_log_handler, "stream", stream)
    return stream


@pytest.mark.parametrize("environment,branch,enabled", [
    ("preview", "dev", True),
    ("preview", "main", False),
    ("preview", "feat/api", False),
    ("production", "dev", False),
    (None, None, False),
])
def test_request_log_only_in_dev_preview(monkeypatch, request_log_output, environment, branch, enabled):
    for key, value in (("VERCEL_ENV", environment), ("VERCEL_GIT_COMMIT_REF", branch)):
        if value is None:
            monkeypatch.delenv(key, raising=False)
        else:
            monkeypatch.setenv(key, value)

    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    output = request_log_output.getvalue()
    if enabled:
        assert re.fullmatch(
            r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z INFO +app\.requests "
            r"api_request method=GET status=200 route=/health duration_ms=\d+\.\d{2} "
            rf"request_id={response.headers['x-request-id']}\n",
            output,
        )
    else:
        assert output == ""


def test_request_logs_hide_private_values(authenticated_client, monkeypatch, request_log_output, caplog):
    monkeypatch.setenv("VERCEL_ENV", "preview")
    monkeypatch.setenv("VERCEL_GIT_COMMIT_REF", "dev")

    client, _ = authenticated_client
    client.headers.update({
        "X-Request-Id": "private-request@example.test",
        "Authorization": "Bearer private-auth-token",
    })
    client.cookies.set("test-cookie", "private-session")
    share = client.get("/api/v1/shares/private-share-token?code=private-query")
    missing = client.get("/private-unmatched-path")
    invalid = client.post("/api/v1/consultations", json={"private-field": "private-body"})

    output = request_log_output.getvalue()
    assert "private-" not in output
    assert "private-" not in caplog.text
    lines = output.splitlines()
    expected = [
        (share, "/api/v1/shares/{token}", 404),
        (missing, "<unmatched>", 404),
        (invalid, "/api/v1/consultations", 422),
    ]
    assert len(lines) == len(expected)
    for line, (response, route, status) in zip(lines, expected):
        assert f"WARNING app.requests api_request method={response.request.method} status={status} route={route} " in line
        assert line.endswith(f"request_id={response.headers['x-request-id']}")


def test_server_error_uses_error_level(db_session, monkeypatch, request_log_output):
    monkeypatch.setenv("VERCEL_ENV", "preview")
    monkeypatch.setenv("VERCEL_GIT_COMMIT_REF", "dev")

    def unavailable(*args, **kwargs):
        raise APIError(503, "TEST_UNAVAILABLE", "Unavailable")

    monkeypatch.setattr(db_session, "scalar", unavailable)
    with TestClient(app) as client:
        response = client.get("/api/v1/shares/test-token")

    assert response.status_code == 503
    output = request_log_output.getvalue()
    assert "ERROR   app.requests api_request method=GET status=503 route=/api/v1/shares/{token} " in output
    assert output.strip().endswith(f"request_id={response.headers['x-request-id']}")
