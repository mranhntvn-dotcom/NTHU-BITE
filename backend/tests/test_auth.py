import time

import pytest
from sqlalchemy import select

from app.core.config import settings
from app.core.security import digest_token, verify_password
from app.modules.auth.models import AuthSession, User

AUTH = "/api/v1/auth"


def credentials(email="synthetic@example.com", password="synthetic-test-password"):
    return {"email": email, "password": password}


def test_register_hashes_password_and_token(client, account, session_factory):
    with session_factory() as db:
        user = db.get(User, account["user"]["id"])
        assert user.password_hash.startswith("$argon2id$")
        assert verify_password(user.password_hash, credentials()["password"])
        assert user.password_hash != credentials()["password"]
        stored = db.scalar(select(AuthSession))
        assert stored.token_hash == digest_token(account["access_token"])
        assert stored.token_hash != account["access_token"]
        lifetime = settings.session_hours * 3600
        assert lifetime - 10 <= stored.expires_at - int(time.time()) <= lifetime
    assert "password_hash" not in account["user"]
    assert len(account["access_token"]) >= 40


def test_login_normalizes_email_and_preserves_id(client, account):
    result = client.post(f"{AUTH}/login", json=credentials("SYNTHETIC@example.com"))
    assert result.status_code == 200
    assert result.json()["user"]["id"] == account["user"]["id"]
    assert result.json()["access_token"] != account["access_token"]
    assert result.headers["cache-control"] == "no-store"


def test_duplicate_registration(client, account):
    result = client.post(
        f"{AUTH}/register", json={**credentials(), "display_name": "Duplicate"}
    )
    assert result.status_code == 409
    assert "error" in result.json()


@pytest.mark.parametrize("email", ["synthetic@example.com", "unknown@example.com"])
def test_bad_credentials_have_same_error(client, account, email):
    result = client.post(f"{AUTH}/login", json=credentials(email, "incorrect-password"))
    assert result.status_code == 401
    assert result.json()["error"]["message"] == "Email or password is incorrect"


def test_missing_and_invalid_auth_rejected(client):
    for auth in ({}, {"Authorization": "Bearer invalid"}, {"Authorization": "Basic invalid"}):
        result = client.get(f"{AUTH}/me", headers=auth)
        assert result.status_code == 401
        assert result.headers["www-authenticate"] == "Bearer"


def test_expired_session_rejected(client, account, headers, session_factory):
    with session_factory() as db:
        session = db.get(AuthSession, digest_token(account["access_token"]))
        session.expires_at = int(time.time()) - 1
        db.commit()
    assert client.get(f"{AUTH}/me", headers=headers).status_code == 401


def test_logout_revokes_only_current_session(client, account, headers):
    second = client.post(f"{AUTH}/login", json=credentials()).json()
    assert client.post(f"{AUTH}/logout", headers=headers).status_code == 204
    assert client.get(f"{AUTH}/me", headers=headers).status_code == 401
    second_headers = {"Authorization": f"Bearer {second['access_token']}"}
    assert client.get(f"{AUTH}/me", headers=second_headers).status_code == 200
    assert client.post(f"{AUTH}/logout", headers=headers).status_code == 401


def test_profile_updates_are_isolated(client, account, headers):
    other = client.post(
        f"{AUTH}/register",
        json={**credentials("other@example.com"), "display_name": "Other"},
    ).json()
    result = client.patch(
        f"{AUTH}/me", headers=headers,
        json={"display_name": " Updated ", "bio": "Synthetic profile"},
    )
    assert result.status_code == 200
    assert result.json()["display_name"] == "Updated"
    assert result.json()["email"] == "synthetic@example.com"
    other_headers = {"Authorization": f"Bearer {other['access_token']}"}
    assert client.get(f"{AUTH}/me", headers=other_headers).json()["display_name"] == "Other"
    assert client.patch(
        f"{AUTH}/me", headers=headers,
        json={"display_name": "Attempt", "user_id": other["user"]["id"]},
    ).status_code == 422


@pytest.mark.parametrize(
    "changes",
    [
        {"display_name": "   "}, {"password": "short"}, {"email": "invalid"},
        {"password": "x" * 129}, {"display_name": "x" * 61},
        {"user_id": "forged"}, {"email": "x" * 255 + "@example.com"},
    ],
)
def test_validation_never_echoes_password(client, changes):
    data = {**credentials(), "display_name": "Synthetic", **changes}
    result = client.post(f"{AUTH}/register", json=data)
    assert result.status_code == 422
    assert data["password"] not in result.text


def test_rate_limit(client):
    for _ in range(10):
        assert client.post(
            f"{AUTH}/login", json=credentials("missing@example.com")
        ).status_code == 401
    limited = client.post(f"{AUTH}/login", json=credentials("missing@example.com"))
    assert limited.status_code == 429
    assert limited.headers["retry-after"] == "60"


def test_health_and_startup_use_migrated_db(client):
    assert client.get("/api/v1/health").json() == {"status": "ok", "schema_version": "0005"}


def test_openapi_documents_safe_error_envelope_and_profile(client):
    contract = client.get("/openapi.json").json()
    error_schema = contract["paths"]["/api/v1/auth/login"]["post"]["responses"]["422"]
    reference = error_schema["content"]["application/json"]["schema"]["$ref"]
    assert reference.endswith("/ErrorResponse")
    profile = contract["components"]["schemas"]["Profile"]["properties"]
    assert "password_hash" not in profile and "password" not in profile
