"""Хеширование паролей (bcrypt) и JWT-токены доступа."""

from datetime import UTC, datetime, timedelta

from jose import jwt

from app.core.config import get_settings
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_password_hash_is_not_plaintext_and_verifies() -> None:
    hashed = hash_password("s3cret-pass")

    assert hashed != "s3cret-pass"
    assert verify_password("s3cret-pass", hashed)


def test_wrong_password_is_rejected() -> None:
    hashed = hash_password("s3cret-pass")

    assert not verify_password("another-pass", hashed)


def test_hashes_are_salted() -> None:
    assert hash_password("same-password") != hash_password("same-password")


def test_access_token_roundtrip() -> None:
    token = create_access_token(subject="42")

    assert decode_access_token(token) == "42"


def test_garbage_token_is_rejected() -> None:
    assert decode_access_token("not-a-jwt") is None


def test_token_signed_with_foreign_secret_is_rejected() -> None:
    settings = get_settings()
    forged = jwt.encode(
        {"sub": "1", "exp": datetime.now(tz=UTC) + timedelta(minutes=5)},
        "some-other-secret-key",
        algorithm=settings.jwt_algorithm,
    )

    assert decode_access_token(forged) is None


def test_expired_token_is_rejected() -> None:
    settings = get_settings()
    expired = jwt.encode(
        {"sub": "1", "exp": datetime.now(tz=UTC) - timedelta(minutes=1)},
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )

    assert decode_access_token(expired) is None


def test_token_without_subject_is_rejected() -> None:
    settings = get_settings()
    no_sub = jwt.encode(
        {"exp": datetime.now(tz=UTC) + timedelta(minutes=5)},
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )

    assert decode_access_token(no_sub) is None
