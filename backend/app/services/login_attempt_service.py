import hashlib
from time import sleep
from datetime import datetime, timedelta

from sqlalchemy import select, or_
from sqlalchemy.exc import OperationalError
from sqlalchemy.dialects.mysql import insert
from sqlalchemy.orm import Session

from app.models.login_attempt import LoginAttempt


WINDOW_MINUTES = 15
COOLDOWN_MINUTES = 15
IDENTIFIER_LIMIT = 5
IP_LIMIT = 20


class RateLimitExceeded(Exception):
    def __init__(self, retry_after: int):
        self.retry_after = max(1, retry_after)
        super().__init__(
            "Too many requests. Please try again later."
        )


def hash_key(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def normalize_identifier(identifier: str) -> str:
    return identifier.strip().lower()


def get_limits(scope: str) -> int:
    if scope == "identifier":
        return IDENTIFIER_LIMIT
    if scope == "ip":
        return IP_LIMIT
    raise ValueError("Invalid rate-limit scope")


def check_rate_limit(db: Session, scope: str, raw_key: str) -> None:
    key_hash = hash_key(raw_key)
    record = db.execute(
        select(LoginAttempt).where(
            LoginAttempt.scope == scope,
            LoginAttempt.key_hash == key_hash,
        )
    ).scalar_one_or_none()

    if record is not None:
        now = datetime.utcnow()
        if record.blocked_until is not None and record.blocked_until > now:
            remaining_seconds = (
                record.blocked_until - now
            ).total_seconds()

            from math import ceil

            raise RateLimitExceeded(ceil(remaining_seconds))


def check_login_rate_limits(
    db: Session,
    identifier: str,
    client_ip: str,
) -> None:
    check_rate_limit(
        db, "identifier", normalize_identifier(identifier)
    )
    check_rate_limit(db, "ip", client_ip)


def record_login_failure(
    db: Session,
    identifier: str,
    client_ip: str,
) -> None:
    keys = [
        ("identifier", hash_key(normalize_identifier(identifier))),
        ("ip", hash_key(client_ip)),
    ]
    keys.sort()

    max_attempts = 4

    for attempt in range(max_attempts):
        now = datetime.utcnow()

        try:
            # Ensure both rate-limit buckets exist.
            for scope, key_hash in keys:
                db.execute(
                    insert(LoginAttempt)
                    .prefix_with("IGNORE")
                    .values(
                        scope=scope,
                        key_hash=key_hash,
                        failed_attempts=0,
                        window_started_at=now,
                        blocked_until=None,
                    )
                )

            # Acquire row locks in a consistent order.
            records = []

            for scope, key_hash in keys:
                record = db.execute(
                    select(LoginAttempt)
                    .where(
                        LoginAttempt.scope == scope,
                        LoginAttempt.key_hash == key_hash,
                    )
                    .with_for_update()
                ).scalar_one()

                records.append((scope, record))

            # Update both counters in the same transaction.
            for scope, record in records:
                window_expired = (
                    now - record.window_started_at
                    >= timedelta(minutes=WINDOW_MINUTES)
                )

                if window_expired:
                    record.failed_attempts = 0
                    record.window_started_at = now
                    record.blocked_until = None

                if (
                    record.blocked_until is not None
                    and record.blocked_until > now
                ):
                    continue

                record.failed_attempts += 1

                if record.failed_attempts >= get_limits(scope):
                    record.blocked_until = (
                        now + timedelta(minutes=COOLDOWN_MINUTES)
                    )

                record.updated_at = now

            db.commit()
            return

        except OperationalError as exc:
            db.rollback()

            mysql_error_code = (
                exc.orig.args[0]
                if getattr(exc, "orig", None)
                and getattr(exc.orig, "args", None)
                else None
            )

            # Retry only MySQL deadlock error 1213.
            if mysql_error_code != 1213:
                raise

            if attempt == max_attempts - 1:
                raise

            sleep(0.025 * (2 ** attempt))

        except Exception:
            db.rollback()
            raise





def consume_action_rate_limits(
    db: Session,
    buckets: list,
    window_minutes: int = 15,
    cooldown_minutes: int = 15,
) -> None:
    """
    Atomically consume multiple action rate-limit buckets.

    Each bucket is: (scope, raw_key, limit).
    The request is allowed up to the configured limit.
    The next request activates the cooldown.
    """
    hashed_buckets = [
        (scope, hash_key(raw_key), limit)
        for scope, raw_key, limit in buckets
    ]
    hashed_buckets.sort(key=lambda item: (item[0], item[1]))

    if not hashed_buckets:
        raise ValueError("At least one rate-limit bucket is required")

    for scope, _, limit in hashed_buckets:
        if not scope or len(scope) > 20 or limit < 1:
            raise ValueError("Invalid rate-limit configuration")

    max_attempts = 4

    for attempt in range(max_attempts):
        now = datetime.utcnow()

        try:
            for scope, key_hash, _ in hashed_buckets:
                db.execute(
                    insert(LoginAttempt)
                    .prefix_with("IGNORE")
                    .values(
                        scope=scope,
                        key_hash=key_hash,
                        failed_attempts=0,
                        window_started_at=now,
                        blocked_until=None,
                    )
                )

            records = []

            for scope, key_hash, limit in hashed_buckets:
                record = db.execute(
                    select(LoginAttempt)
                    .where(
                        LoginAttempt.scope == scope,
                        LoginAttempt.key_hash == key_hash,
                    )
                    .with_for_update()
                ).scalar_one()

                records.append((record, limit))

            retry_after = 0

            for record, limit in records:
                if (
                    record.blocked_until is not None
                    and record.blocked_until > now
                ):
                    remaining = (
                        record.blocked_until - now
                    ).total_seconds()
                    from math import ceil
                    retry_after = max(retry_after, ceil(remaining))
                    continue

                window_expired = (
                    now - record.window_started_at
                    >= timedelta(minutes=window_minutes)
                )

                if window_expired:
                    record.failed_attempts = 0
                    record.window_started_at = now
                    record.blocked_until = None

                if record.failed_attempts >= limit:
                    record.blocked_until = (
                        now + timedelta(minutes=cooldown_minutes)
                    )
                    retry_after = max(
                        retry_after,
                        cooldown_minutes * 60,
                    )

            if retry_after:
                db.commit()
                raise RateLimitExceeded(retry_after)

            for record, _ in records:
                record.failed_attempts += 1
                record.updated_at = now

            db.commit()
            return

        except RateLimitExceeded:
            raise

        except OperationalError as exc:
            db.rollback()

            mysql_error_code = (
                exc.orig.args[0]
                if getattr(exc, "orig", None)
                and getattr(exc.orig, "args", None)
                else None
            )

            if mysql_error_code != 1213:
                raise

            if attempt == max_attempts - 1:
                raise

            sleep(0.025 * (2 ** attempt))

        except Exception:
            db.rollback()
            raise

    raise RuntimeError("Rate-limit transaction could not be completed")

def reset_identifier_attempts(
    db: Session,
    identifier: str,
    commit: bool = True,
) -> None:
    key_hash = hash_key(normalize_identifier(identifier))

    try:
        record = db.execute(
            select(LoginAttempt)
            .where(
                LoginAttempt.scope == "identifier",
                LoginAttempt.key_hash == key_hash,
            )
            .with_for_update()
        ).scalar_one_or_none()

        if record is not None:
            now = datetime.utcnow()
            record.failed_attempts = 0
            record.window_started_at = now
            record.blocked_until = None
            record.updated_at = now

        if commit:
            db.commit()

    except Exception:
        db.rollback()
        raise


def cleanup_old_login_attempts(
    db: Session,
    retention_days: int = 30,
) -> int:
    """
    Delete old inactive login-attempt records.
    Preserve records with an active cooldown.
    Returns the number of deleted records.
    """
    if (
        not isinstance(retention_days, int)
        or isinstance(retention_days, bool)
        or retention_days < 1
    ):
        raise ValueError("retention_days must be a positive integer")

    now = datetime.utcnow()
    cutoff = now - timedelta(days=retention_days)

    try:
        deleted_count = (
            db.query(LoginAttempt)
            .filter(
                LoginAttempt.updated_at < cutoff,
                or_(
                    LoginAttempt.blocked_until.is_(None),
                    LoginAttempt.blocked_until <= now,
                ),
            )
            .delete(synchronize_session=False)
        )
        db.commit()
        return deleted_count

    except Exception:
        db.rollback()
        raise
