import time

import pytest
from sqlalchemy import select

from app.core.config import settings
from app.core.security import digest_token, verify_password
from app.modules.auth.models import AuthSession, User

AUTH = "/api/v1/auth"


def credentials(username="synthetic", password="synthetic-test-password"):
    return {"username": username, "password": password}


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


def test_login_normalizes_username_and_preserves_id(client, account):
    result = client.post(f"{AUTH}/login", json=credentials(" SYNTHETIC "))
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


@pytest.mark.parametrize("username", ["synthetic", "unknown"])
def test_bad_credentials_have_same_error(client, account, username):
    result = client.post(f"{AUTH}/login", json=credentials(username, "incorrect-password"))
    assert result.status_code == 401
    assert result.json()["error"]["message"] == "Username or password is incorrect"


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
        json={**credentials("other"), "display_name": "Other"},
    ).json()
    result = client.patch(
        f"{AUTH}/me", headers=headers,
        json={"display_name": " Updated ", "bio": "Synthetic profile"},
    )
    assert result.status_code == 200
    assert result.json()["display_name"] == "Updated"
    assert result.json()["username"] == "synthetic"
    other_headers = {"Authorization": f"Bearer {other['access_token']}"}
    assert client.get(f"{AUTH}/me", headers=other_headers).json()["display_name"] == "Other"
    assert client.patch(
        f"{AUTH}/me", headers=headers,
        json={"display_name": "Attempt", "user_id": other["user"]["id"]},
    ).status_code == 422


@pytest.mark.parametrize(
    "changes",
    [
        {"display_name": "   "}, {"password": "short"}, {"username": "invalid username"},
        {"password": "x" * 129}, {"display_name": "x" * 61},
        {"user_id": "forged"}, {"username": "x" * 31},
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
            f"{AUTH}/login", json=credentials("missing")
        ).status_code == 401
    limited = client.post(f"{AUTH}/login", json=credentials("missing"))
    assert limited.status_code == 429
    assert limited.headers["retry-after"] == "60"


def test_health_and_startup_use_migrated_db(client):
    from app.main import SCHEMA_VERSION
    assert client.get("/api/v1/health").json() == {
        "status": "ok", "schema_version": SCHEMA_VERSION,
        "together_confirmation_mode": "gps",
    }


def test_openapi_documents_safe_error_envelope_and_profile(client):
    contract = client.get("/openapi.json").json()
    error_schema = contract["paths"]["/api/v1/auth/login"]["post"]["responses"]["422"]
    reference = error_schema["content"]["application/json"]["schema"]["$ref"]
    assert reference.endswith("/ErrorResponse")
    profile = contract["components"]["schemas"]["Profile"]["properties"]
    assert "password_hash" not in profile and "password" not in profile
    assert "username" in profile and "email" not in profile


def test_register_requires_only_username_and_password(client, session_factory):
    response = client.post(f"{AUTH}/register", json=credentials(" Student_01 "))
    assert response.status_code == 201
    user = response.json()["user"]
    assert user["username"] == user["display_name"] == "student_01"
    assert "email" not in user
    with session_factory() as db:
        stored = db.get(User, user["id"])
        assert stored.username == "student_01"
        assert verify_password(stored.password_hash, credentials()["password"])
    assert client.post(f"{AUTH}/register", json=credentials("STUDENT_01")).status_code == 409


@pytest.mark.parametrize("username", [
    "ab", "a" * 31, "two words", "_start", "student@example.com", "tên", "🙂🙂🙂",
])
def test_new_username_validation(client, username):
    result = client.post(f"{AUTH}/register", json=credentials(username))
    assert result.status_code == 422
    assert credentials()["password"] not in result.text


def test_legacy_account_identifier_hash_and_session_survive(
    client, account, headers, session_factory,
):
    with session_factory() as db:
        user = db.get(User, account["user"]["id"])
        original_hash = user.password_hash
        user.email = "legacy@example.com"
        db.commit()
    response = client.post(f"{AUTH}/login", json=credentials(" LEGACY@EXAMPLE.COM "))
    assert response.status_code == 200
    assert response.json()["user"]["id"] == account["user"]["id"]
    assert response.json()["user"]["username"] == "legacy@example.com"
    assert client.get(f"{AUTH}/me", headers=headers).status_code == 200
    with session_factory() as db:
        assert db.get(User, account["user"]["id"]).password_hash == original_hash


def test_email_is_not_an_auth_input_and_password_spaces_are_preserved(client):
    data = credentials("spaced", "  synthetic-test-password  ")
    assert client.post(f"{AUTH}/register", json=data).status_code == 201
    assert client.post(f"{AUTH}/login", json=data).status_code == 200
    assert client.post(f"{AUTH}/login", json=credentials("spaced")).status_code == 401
    for action in ("register", "login"):
        assert client.post(f"{AUTH}/{action}", json={
            **data, "email": "unneeded@example.com",
        }).status_code == 422
