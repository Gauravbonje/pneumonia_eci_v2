"""Authentication, OTP provider interface, opaque session lifecycle, and RBAC dependencies."""

from __future__ import annotations

import secrets
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Protocol

from fastapi import APIRouter, Cookie, Depends, Header, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from apps.api.app.audit.service import record_audit_event
from apps.api.app.core.errors import DomainError
from apps.api.app.core.rate_limit import rate_limiter
from platform_shared.config import get_settings
from platform_shared.database import get_db
from platform_shared.models import AuthSession, Membership, Organization, OtpChallenge, User
from platform_shared.security import (
    constant_time_equals,
    generate_opaque_token,
    hash_token,
    normalize_phone,
    verify_password,
)

SESSION_COOKIE_NAME = "eci_session"
router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


class OtpProvider(Protocol):
    provider_name: str

    def send_code(self, phone_e164: str, code: str) -> bool:
        ...


class DevelopmentOtpProvider:
    """Explicitly development-only OTP provider; never claims external delivery."""

    provider_name = "development_only"

    def send_code(self, phone_e164: str, code: str) -> bool:
        # Intentionally does not transmit externally or expose codes in HTTP responses.
        return True


class DisabledWhatsAppOtpProvider:
    """Adapter placeholder for future Meta WhatsApp Cloud API integration (unconfigured/unpaid)."""

    provider_name = "whatsapp_disabled"

    def send_code(self, phone_e164: str, code: str) -> bool:
        raise RuntimeError("WhatsApp OTP provider requires Meta Cloud API credentials and template approval.")


class LoginRequest(BaseModel):
    phone: str = Field(min_length=7, max_length=32)
    password: str = Field(min_length=1, max_length=128)
    organization_slug: str | None = Field(default=None, max_length=64)


class OtpRequestPayload(BaseModel):
    phone: str = Field(min_length=7, max_length=32)


class OtpVerifyPayload(BaseModel):
    phone: str = Field(min_length=7, max_length=32)
    code: str = Field(min_length=4, max_length=12)
    organization_slug: str | None = Field(default=None, max_length=64)


@dataclass(frozen=True)
class AuthContext:
    session_id: uuid.UUID
    user: User
    organization: Organization
    role: str
    csrf_secret: str


def _set_session_cookie(response: Response, raw_token: str, max_age_seconds: int) -> None:
    settings = get_settings()
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=raw_token,
        max_age=max_age_seconds,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
        path="/",
    )


def get_current_auth(
    request: Request,
    eci_session: str | None = Cookie(default=None, alias=SESSION_COOKIE_NAME),
    db: Session = Depends(get_db),
) -> AuthContext:
    if not eci_session:
        raise DomainError(401, "AUTH_REQUIRED", "Authentication required.")

    token_digest = hash_token(eci_session)
    now = datetime.now(timezone.utc)
    sess = db.scalar(
        select(AuthSession).where(
            AuthSession.token_hash == token_digest,
            AuthSession.revoked_at.is_(None),
            AuthSession.expires_at > now,
        )
    )
    if sess is None:
        raise DomainError(401, "SESSION_INVALID", "Session is invalid or expired.")

    user = db.scalar(select(User).where(User.id == sess.user_id, User.is_active.is_(True)))
    org = db.scalar(
        select(Organization).where(Organization.id == sess.organization_id, Organization.is_active.is_(True))
    )
    membership = db.scalar(
        select(Membership).where(
            Membership.user_id == sess.user_id,
            Membership.organization_id == sess.organization_id,
            Membership.is_active.is_(True),
        )
    )
    if user is None or org is None or membership is None:
        raise DomainError(401, "SESSION_INACTIVE", "Account or organization access is disabled.")

    return AuthContext(
        session_id=sess.id,
        user=user,
        organization=org,
        role=membership.role,
        csrf_secret=sess.csrf_secret,
    )


def verify_csrf(
    request: Request,
    x_csrf_token: str | None = Header(default=None, alias="X-CSRF-Token"),
    auth: AuthContext = Depends(get_current_auth),
) -> AuthContext:
    if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
        if not x_csrf_token or not constant_time_equals(x_csrf_token, auth.csrf_secret):
            raise DomainError(403, "CSRF_INVALID", "Invalid or missing CSRF verification token.")
    return auth


def require_roles(*allowed_roles: str):
    def _guard(auth: AuthContext = Depends(get_current_auth)) -> AuthContext:
        if auth.role not in allowed_roles:
            raise DomainError(403, "ROLE_FORBIDDEN", "Insufficient permissions for this operation.")
        return auth

    return _guard


def require_roles_with_csrf(*allowed_roles: str):
    def _guard(auth: AuthContext = Depends(verify_csrf)) -> AuthContext:
        if auth.role not in allowed_roles:
            raise DomainError(403, "ROLE_FORBIDDEN", "Insufficient permissions for this operation.")
        return auth

    return _guard


def _issue_session(
    db: Session,
    *,
    user: User,
    org: Organization,
    membership: Membership,
    request: Request,
    response: Response,
) -> dict:
    settings = get_settings()
    raw_token = generate_opaque_token(32)
    csrf_secret = generate_opaque_token(24)
    expires_at = datetime.now(timezone.utc) + timedelta(hours=settings.session_ttl_hours)

    sess = AuthSession(
        user_id=user.id,
        organization_id=org.id,
        token_hash=hash_token(raw_token),
        csrf_secret=csrf_secret,
        ip_address=request.client.host if request.client else None,
        user_agent=(request.headers.get("user-agent") or "")[:250],
        expires_at=expires_at,
    )
    db.add(sess)
    db.flush()

    record_audit_event(
        db,
        action="AUTH_LOGIN_SUCCESS",
        resource_type="auth_session",
        resource_id=str(sess.id),
        organization_id=org.id,
        actor_user_id=user.id,
        ip_address=request.client.host if request.client else None,
        details={"role": membership.role},
    )
    db.commit()

    _set_session_cookie(response, raw_token, settings.session_ttl_hours * 3600)
    return {
        "user": {
            "id": str(user.id),
            "phone_e164": user.phone_e164,
            "full_name": user.full_name,
            "phone_verified": user.phone_verified,
        },
        "organization": {
            "id": str(org.id),
            "slug": org.slug,
            "name": org.name,
        },
        "role": membership.role,
        "csrf_token": csrf_secret,
        "expires_at": expires_at.isoformat(),
    }


@router.post("/login")
def login(payload: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    client_ip = request.client.host if request.client else "unknown"
    try:
        phone_e164 = normalize_phone(payload.phone)
    except ValueError:
        allowed, retry_after = rate_limiter.check(f"login:{client_ip}:invalid", limit=10, window_seconds=60)
        if not allowed:
            raise DomainError(429, "RATE_LIMITED", "Too many authentication attempts.", {"Retry-After": str(retry_after)})
        raise DomainError(401, "INVALID_CREDENTIALS", "Invalid phone number or password.")

    allowed, retry_after = rate_limiter.check(f"login:{client_ip}:{phone_e164}", limit=5, window_seconds=60)
    if not allowed:
        raise DomainError(
            429,
            "RATE_LIMITED",
            "Too many login attempts. Try again later.",
            {"Retry-After": str(retry_after)},
        )

    user = db.scalar(select(User).where(User.phone_e164 == phone_e164))
    if user is None or not user.is_active or not verify_password(payload.password, user.password_hash):
        record_audit_event(
            db,
            action="AUTH_LOGIN_FAILED",
            resource_type="user",
            resource_id=str(user.id) if user else None,
            outcome="DENIED",
            ip_address=client_ip,
            details={"reason": "invalid_credentials"},
        )
        db.commit()
        raise DomainError(401, "INVALID_CREDENTIALS", "Invalid phone number or password.")

    stmt = (
        select(Membership, Organization)
        .join(Organization, Organization.id == Membership.organization_id)
        .where(
            Membership.user_id == user.id,
            Membership.is_active.is_(True),
            Organization.is_active.is_(True),
        )
    )
    if payload.organization_slug:
        stmt = stmt.where(Organization.slug == payload.organization_slug)

    row = db.execute(stmt.order_by(Membership.created_at.asc())).first()
    if row is None:
        raise DomainError(403, "NO_ACTIVE_MEMBERSHIP", "No active organization membership found.")
    membership, org = row
    return _issue_session(db, user=user, org=org, membership=membership, request=request, response=response)


@router.post("/logout")
def logout(
    request: Request,
    response: Response,
    auth: AuthContext = Depends(verify_csrf),
    db: Session = Depends(get_db),
):
    sess = db.get(AuthSession, auth.session_id)
    if sess is not None and sess.revoked_at is None:
        sess.revoked_at = datetime.now(timezone.utc)
        record_audit_event(
            db,
            action="AUTH_LOGOUT",
            resource_type="auth_session",
            resource_id=str(sess.id),
            organization_id=auth.organization.id,
            actor_user_id=auth.user.id,
            ip_address=request.client.host if request.client else None,
        )
        db.commit()

    response.delete_cookie(key=SESSION_COOKIE_NAME, path="/")
    return {"status": "logged_out"}


@router.get("/me")
def me(auth: AuthContext = Depends(get_current_auth)):
    return {
        "user": {
            "id": str(auth.user.id),
            "phone_e164": auth.user.phone_e164,
            "full_name": auth.user.full_name,
            "phone_verified": auth.user.phone_verified,
        },
        "organization": {
            "id": str(auth.organization.id),
            "slug": auth.organization.slug,
            "name": auth.organization.name,
        },
        "role": auth.role,
        "csrf_token": auth.csrf_secret,
    }


@router.post("/otp/request")
def request_otp(payload: OtpRequestPayload, request: Request, db: Session = Depends(get_db)):
    settings = get_settings()
    if not settings.dev_otp_enabled or settings.app_env != "development":
        raise DomainError(
            501,
            "OTP_PROVIDER_DISABLED",
            "OTP authentication is disabled in this configuration. Use phone and password login.",
        )

    try:
        phone_e164 = normalize_phone(payload.phone)
    except ValueError:
        raise DomainError(400, "INVALID_PHONE", "Invalid phone number.")

    allowed, retry_after = rate_limiter.check(f"otp_req:{phone_e164}", limit=3, window_seconds=300)
    if not allowed:
        raise DomainError(429, "RATE_LIMITED", "Too many OTP requests.", {"Retry-After": str(retry_after)})

    code = f"{secrets.randbelow(900000) + 100000}"
    provider = DevelopmentOtpProvider()
    provider.send_code(phone_e164, code)

    challenge = OtpChallenge(
        phone_e164=phone_e164,
        provider_name=provider.provider_name,
        code_hash=hash_token(f"{phone_e164}:{code}:{settings.app_secret_key}"),
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=5),
    )
    db.add(challenge)
    db.commit()
    return {
        "status": "accepted",
        "provider": provider.provider_name,
        "message": "Development-only OTP challenge created.",
    }


@router.post("/otp/verify")
def verify_otp(payload: OtpVerifyPayload, request: Request, response: Response, db: Session = Depends(get_db)):
    settings = get_settings()
    if not settings.dev_otp_enabled or settings.app_env != "development":
        raise DomainError(501, "OTP_PROVIDER_DISABLED", "OTP verification is disabled.")

    try:
        phone_e164 = normalize_phone(payload.phone)
    except ValueError:
        raise DomainError(400, "INVALID_PHONE", "Invalid phone number.")

    now = datetime.now(timezone.utc)
    challenge = db.scalar(
        select(OtpChallenge)
        .where(
            OtpChallenge.phone_e164 == phone_e164,
            OtpChallenge.consumed_at.is_(None),
            OtpChallenge.expires_at > now,
        )
        .order_by(OtpChallenge.created_at.desc())
    )
    if challenge is None or challenge.attempt_count >= challenge.max_attempts:
        raise DomainError(401, "OTP_INVALID", "OTP challenge is invalid or expired.")

    expected = hash_token(f"{phone_e164}:{payload.code}:{settings.app_secret_key}")
    if not constant_time_equals(expected, challenge.code_hash):
        challenge.attempt_count += 1
        db.commit()
        raise DomainError(401, "OTP_INVALID", "Invalid OTP code.")

    challenge.consumed_at = now
    user = db.scalar(select(User).where(User.phone_e164 == phone_e164, User.is_active.is_(True)))
    if user is None:
        db.commit()
        raise DomainError(401, "OTP_INVALID", "Account unavailable.")

    stmt = (
        select(Membership, Organization)
        .join(Organization, Organization.id == Membership.organization_id)
        .where(Membership.user_id == user.id, Membership.is_active.is_(True), Organization.is_active.is_(True))
    )
    if payload.organization_slug:
        stmt = stmt.where(Organization.slug == payload.organization_slug)
    row = db.execute(stmt.order_by(Membership.created_at.asc())).first()
    if row is None:
        db.commit()
        raise DomainError(403, "NO_ACTIVE_MEMBERSHIP", "No active organization membership.")
    membership, org = row
    return _issue_session(db, user=user, org=org, membership=membership, request=request, response=response)
