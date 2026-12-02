from datetime import datetime, timedelta, timezone

import httpx
import pytest
from pydantic import SecretStr
from sqlalchemy import select

from app.auth import token_hash
from app.config import get_settings
from app.models import AuthIdentity, Consultation, RealtimeCall, ServiceSession, ShareLink, User


WITHDRAWAL_PATH = "/api/v1/users/me/withdrawal"


@pytest.fixture
def kakao_identity(authenticated_client, db_session, monkeypatch):
    _, user = authenticated_client
    identity = AuthIdentity(user_id=user.id, provider="kakao", provider_user_id="12345")
    db_session.add(identity)
    db_session.commit()
    monkeypatch.setattr(get_settings(), "kakao_admin_key", SecretStr("test-admin-key"))
    return identity


def test_withdrawal_unlinks_kakao_and_revokes_all_sessions(
    authenticated_client, db_session, kakao_identity, monkeypatch,
):
    client, user = authenticated_client
    user.addressing_mode = "CUSTOM"
    user.nickname = "테스트"
    now = datetime.now(timezone.utc)
    other_user = User()
    consultation = Consultation(
        user_id=user.id, deck_order=[], voice_reservation="reservation",
        voice_reservation_until=now + timedelta(minutes=1),
    )
    db_session.add_all([other_user, consultation])
    db_session.flush()
    own_session = ServiceSession(
        user_id=user.id, token_hash=token_hash("second-device"), expires_at=now + timedelta(days=1),
    )
    other_session = ServiceSession(
        user_id=other_user.id, token_hash=token_hash("other-user"), expires_at=now + timedelta(days=1),
    )
    call = RealtimeCall(id="rtc_test", consultation_id=consultation.id, hangup_at=now + timedelta(minutes=2))
    share = ShareLink(consultation_id=consultation.id, token_hash=token_hash("share"), hook_text="공유")
    db_session.add_all([own_session, other_session, call, share])
    db_session.commit()

    def unlink(url, *, headers, data, timeout):
        assert url == "https://kapi.kakao.com/v1/user/unlink"
        assert headers == {"Authorization": "KakaoAK test-admin-key"}
        assert data == {"target_id_type": "user_id", "target_id": kakao_identity.provider_user_id}
        assert timeout == 5
        return httpx.Response(200, json={"id": 12345})

    monkeypatch.setattr("app.auth.httpx.post", unlink)
    assert client.get("/api/v1/shares/share").status_code == 200

    origin = get_settings().public_web_origin.rstrip("/")
    response = client.post(WITHDRAWAL_PATH, json={"reason": "  더 이상 사용하지 않아요.  "}, headers={"Origin": origin})

    assert response.status_code == 204
    assert response.content == b""
    assert "Max-Age=0" in response.headers["set-cookie"]
    assert user.withdrawal_reason == "더 이상 사용하지 않아요."
    assert user.withdrawn_at is not None
    assert user.nickname is None
    assert db_session.get(AuthIdentity, kakao_identity.id) is None
    sessions = db_session.scalars(select(ServiceSession).where(ServiceSession.user_id == user.id)).all()
    assert len(sessions) == 2
    assert all(session.revoked_at is not None for session in sessions)
    assert other_session.revoked_at is None
    assert consultation.voice_reservation is None
    assert call.hangup_at == user.withdrawn_at
    assert client.get("/api/v1/shares/share").status_code == 404

    session_cookie = get_settings().session_cookie_name
    client.cookies.set(session_cookie, "second-device")
    assert client.get("/api/v1/users/me").status_code == 401
    assert client.post(WITHDRAWAL_PATH, json={"reason": "다시 요청"}).status_code == 401
    assert user.withdrawal_reason == "더 이상 사용하지 않아요."


@pytest.mark.parametrize("body", [{}, {"reason": " \t "}, {"reason": "x" * 501}, {"reason": "x\x00"}])
def test_withdrawal_rejects_invalid_reasons(authenticated_client, body):
    client, user = authenticated_client
    response = client.post(WITHDRAWAL_PATH, json=body)
    assert response.status_code == 422
    assert user.withdrawn_at is None


def test_withdrawal_rejects_untrusted_origin(authenticated_client):
    client, user = authenticated_client
    response = client.post(WITHDRAWAL_PATH, json={"reason": "테스트"}, headers={"Origin": "https://untrusted.example"})
    assert response.status_code == 403
    assert user.withdrawn_at is None


def test_withdrawal_can_retry_after_kakao_failure(authenticated_client, kakao_identity, monkeypatch):
    client, user = authenticated_client
    settings = get_settings()
    monkeypatch.setattr(settings, "kakao_admin_key", None)
    assert client.post(WITHDRAWAL_PATH, json={"reason": "테스트"}).status_code == 503

    monkeypatch.setattr(settings, "kakao_admin_key", SecretStr("test-admin-key"))
    responses = iter([httpx.Response(401, json={"code": -401}), httpx.Response(400, json={"code": -101})])
    monkeypatch.setattr("app.auth.httpx.post", lambda *args, **kwargs: next(responses))
    assert client.post(WITHDRAWAL_PATH, json={"reason": "테스트"}).status_code == 502
    assert user.withdrawn_at is None
    assert client.get("/api/v1/users/me").status_code == 200

    assert client.post(WITHDRAWAL_PATH, json={"reason": "테스트"}).status_code == 204
    assert user.withdrawal_reason == "테스트"
