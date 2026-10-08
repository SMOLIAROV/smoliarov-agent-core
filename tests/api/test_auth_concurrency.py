from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from threading import Barrier
from uuid import uuid4

from sqlalchemy.orm import sessionmaker
from starlette.requests import Request

from api.core.responses.errors import (
    InvalidVerificationCodeError,
    VerificationCodeCooldownError,
)
from api.db.models import Session, User, VerificationCode
from api.endpoints.v1.auth.services.facade import AuthService


def _http_request() -> Request:
    return Request(
        {
            "type": "http",
            "http_version": "1.1",
            "method": "POST",
            "scheme": "http",
            "path": "/v1/auth/verif",
            "raw_path": b"/v1/auth/verif",
            "query_string": b"",
            "headers": [(b"user-agent", b"concurrency-test")],
            "server": ("testserver", 80),
            "client": ("127.0.0.1", 12345),
        }
    )


def _add_code(session_factory, email: str, *, age_seconds: int) -> None:
    now = datetime.now(UTC)
    session = session_factory()
    try:
        session.add(
            VerificationCode(
                email=email,
                code_hash=VerificationCode.hash_code("123456"),
                created_at=now - timedelta(seconds=age_seconds),
                expires_at=now + timedelta(minutes=4),
            )
        )
        session.commit()
    finally:
        session.close()


def _cleanup_email(session_factory, email: str) -> None:
    session = session_factory()
    try:
        session.query(User).filter(User.email == email).delete(
            synchronize_session=False
        )
        session.query(VerificationCode).filter(VerificationCode.email == email).delete(
            synchronize_session=False
        )
        session.commit()
    finally:
        session.close()


def test_concurrent_resend_creates_only_one_active_code(engine):
    email = f"{uuid4()}@example.com"
    session_factory = sessionmaker(bind=engine)

    _add_code(session_factory, email, age_seconds=31)

    barrier = Barrier(2)

    def resend():
        session = session_factory()
        try:
            barrier.wait(timeout=5)
            result = AuthService(session).resend_verification_code(email)
            return "success", result.status
        except VerificationCodeCooldownError:
            return "cooldown", None
        finally:
            session.rollback()
            session.close()

    try:
        with ThreadPoolExecutor(max_workers=2) as executor:
            outcomes = list(executor.map(lambda _: resend(), range(2)))

        assert outcomes.count(("success", "success")) == 1
        assert outcomes.count(("cooldown", None)) == 1
        check_session = session_factory()
        try:
            active_codes = (
                check_session.query(VerificationCode)
                .filter(
                    VerificationCode.email == email,
                    VerificationCode.used_at.is_(None),
                    VerificationCode.revoked_at.is_(None),
                    VerificationCode.expires_at > datetime.now(UTC),
                )
                .all()
            )
            assert len(active_codes) == 1
        finally:
            check_session.close()
    finally:
        _cleanup_email(session_factory, email)


def test_concurrent_request_and_resend_create_only_one_active_code(engine):
    email = f"{uuid4()}@example.com"
    session_factory = sessionmaker(bind=engine)
    barrier = Barrier(2)

    def invoke(operation):
        session = session_factory()
        try:
            barrier.wait(timeout=5)
            service = AuthService(session)
            if operation == "request":
                result = service.authenticate_with_email(email)
            else:
                result = service.resend_verification_code(email)
            return "success", result.status
        except VerificationCodeCooldownError:
            return "cooldown", None
        finally:
            session.rollback()
            session.close()

    try:
        with ThreadPoolExecutor(max_workers=2) as executor:
            outcomes = list(executor.map(invoke, ("request", "resend")))

        assert outcomes.count(("success", "success")) == 1
        assert outcomes.count(("cooldown", None)) == 1

        check_session = session_factory()
        try:
            active_count = (
                check_session.query(VerificationCode)
                .filter(
                    VerificationCode.email == email,
                    VerificationCode.used_at.is_(None),
                    VerificationCode.revoked_at.is_(None),
                    VerificationCode.expires_at > datetime.now(UTC),
                )
                .count()
            )
            assert active_count == 1
        finally:
            check_session.close()
    finally:
        _cleanup_email(session_factory, email)


def test_concurrent_verification_consumes_code_only_once(engine):
    email = f"{uuid4()}@example.com"
    session_factory = sessionmaker(bind=engine)
    _add_code(session_factory, email, age_seconds=0)
    barrier = Barrier(2)

    def verify():
        session = session_factory()
        try:
            barrier.wait(timeout=5)
            result = AuthService(session).verification_email(
                request=_http_request(),
                email=email,
                user_code="123456",
            )
            return "success", bool(result.session_token)
        except InvalidVerificationCodeError:
            return "invalid_code", None
        finally:
            session.rollback()
            session.close()

    try:
        with ThreadPoolExecutor(max_workers=2) as executor:
            outcomes = list(executor.map(lambda _: verify(), range(2)))

        assert outcomes.count(("success", True)) == 1
        assert outcomes.count(("invalid_code", None)) == 1

        check_session = session_factory()
        try:
            assert check_session.query(User).filter(User.email == email).count() == 1
            assert (
                check_session.query(Session)
                .join(User)
                .filter(User.email == email)
                .count()
                == 1
            )
        finally:
            check_session.close()
    finally:
        _cleanup_email(session_factory, email)


def test_concurrent_verification_and_resend_share_email_lock(engine):
    email = f"{uuid4()}@example.com"
    session_factory = sessionmaker(bind=engine)
    _add_code(session_factory, email, age_seconds=31)
    barrier = Barrier(2)

    def verify():
        session = session_factory()
        try:
            barrier.wait(timeout=5)
            AuthService(session).verification_email(
                request=_http_request(),
                email=email,
                user_code="123456",
            )
            return "verified"
        except InvalidVerificationCodeError:
            return "invalid_code"
        finally:
            session.rollback()
            session.close()

    def resend():
        session = session_factory()
        try:
            barrier.wait(timeout=5)
            AuthService(session).resend_verification_code(email)
            return "resent"
        finally:
            session.rollback()
            session.close()

    try:
        with ThreadPoolExecutor(max_workers=2) as executor:
            verify_future = executor.submit(verify)
            resend_future = executor.submit(resend)
            outcomes = [verify_future.result(), resend_future.result()]

        assert "resent" in outcomes
        assert outcomes.count("verified") + outcomes.count("invalid_code") == 1

        check_session = session_factory()
        try:
            active_count = (
                check_session.query(VerificationCode)
                .filter(
                    VerificationCode.email == email,
                    VerificationCode.used_at.is_(None),
                    VerificationCode.revoked_at.is_(None),
                    VerificationCode.expires_at > datetime.now(UTC),
                )
                .count()
            )
            assert active_count == 1
        finally:
            check_session.close()
    finally:
        _cleanup_email(session_factory, email)
