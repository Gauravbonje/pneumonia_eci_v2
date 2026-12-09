"""Security utilities: Argon2id hashing, E.164 phone normalization, token hashing, and log redaction."""

from __future__ import annotations

import hashlib
import hmac
import re
import secrets
from typing import Any

import phonenumbers
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError

_PASSWORD_HASHER = PasswordHasher(
    time_cost=2,
    memory_cost=65536,
    parallelism=2,
    hash_len=32,
    salt_len=16,
)

_SENSITIVE_KEY_PATTERN = re.compile(
    r"(password|secret|token|cookie|authorization|api_key|otp|code_hash)",
    re.IGNORECASE,
)


def normalize_phone(raw_phone: str, default_region: str = "IN") -> str:
    """Parse and normalize a phone number into strict E.164 format."""
    cleaned = raw_phone.strip()
    if not cleaned:
        raise ValueError("Phone number is required.")
    try:
        parsed = phonenumbers.parse(cleaned, None if cleaned.startswith("+") else default_region)
    except phonenumbers.NumberParseException as exc:
        raise ValueError("Invalid phone number format.") from exc

    if not phonenumbers.is_valid_number(parsed):
        raise ValueError("Invalid phone number.")
    return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)


def hash_password(password: str) -> str:
    """Hash a plaintext password using Argon2id."""
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters.")
    return _PASSWORD_HASHER.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password against its Argon2id hash in constant time."""
    try:
        return bool(_PASSWORD_HASHER.verify(password_hash, password))
    except (VerifyMismatchError, InvalidHashError):
        return False


def generate_opaque_token(nbytes: int = 32) -> str:
    return secrets.token_urlsafe(nbytes)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def constant_time_equals(a: str, b: str) -> bool:
    return hmac.compare_digest(a.encode("utf-8"), b.encode("utf-8"))


def sanitize_filename(filename: str) -> str:
    """Produce a display-only sanitized filename without path components."""
    base = filename.replace("\\", "/").split("/")[-1]
    cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", base).strip("._")
    return (cleaned or "upload.jpg")[:160]


def redact_sensitive_fields(payload: dict[str, Any]) -> dict[str, Any]:
    """Recursively mask sensitive fields before writing structured logs."""
    redacted: dict[str, Any] = {}
    for key, value in payload.items():
        if _SENSITIVE_KEY_PATTERN.search(str(key)):
            redacted[key] = "[REDACTED]"
        elif isinstance(value, dict):
            redacted[key] = redact_sensitive_fields(value)
        else:
            redacted[key] = value
    return redacted
