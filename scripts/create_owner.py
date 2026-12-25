#!/usr/bin/env python3
"""Create the single owner account (PLAN.md §4: personal-use MVP).

Usage (inside the api container or a venv with the API installed):

    python scripts/create_owner.py --email you@example.com --timezone Africa/Lagos

The password is prompted securely (never passed as an argument or logged).
Requires the database schema (``alembic upgrade head``) to exist.

Exit codes: 0 created/reset, 1 refused (email exists without --reset-password),
2 configuration/database problem.
"""
from __future__ import annotations

import argparse
import asyncio
import getpass
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "services" / "api"))

from sqlalchemy import select  # noqa: E402

from app.auth.security import hash_password  # noqa: E402
from app.db.models import AuditLog, SystemState, User  # noqa: E402
from app.db.session import get_session_factory  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create or reset the owner account.")
    parser.add_argument("--email", required=True, help="Owner login email")
    parser.add_argument("--timezone", default="UTC", help="Display timezone, e.g. Africa/Lagos")
    parser.add_argument(
        "--reset-password",
        action="store_true",
        help="Replace the password if the account already exists",
    )
    return parser.parse_args()


async def run(args: argparse.Namespace) -> int:
    email = args.email.strip().lower()
    password = getpass.getpass("New owner password: ")
    confirm = getpass.getpass("Repeat password: ")
    if password != confirm:
        print("Passwords do not match.", file=sys.stderr)
        return 1
    if len(password) < 12:
        print("Use at least 12 characters for the owner password.", file=sys.stderr)
        return 1

    try:
        async with get_session_factory()() as session:
            existing = (
                await session.execute(select(User).where(User.email == email))
            ).scalar_one_or_none()
            if existing is not None and not args.reset_password:
                print(
                    "An account with that email already exists. "
                    "Re-run with --reset-password to change its password.",
                    file=sys.stderr,
                )
                return 1

            if existing is None:
                user = User(
                    email=email,
                    password_hash=hash_password(password),
                    timezone=args.timezone,
                )
                session.add(user)
                action = "owner.created"
            else:
                existing.password_hash = hash_password(password)
                if args.timezone:
                    existing.timezone = args.timezone
                action = "owner.password_reset"

            if await session.get(SystemState, 1) is None:
                session.add(SystemState(id=1))

            session.add(AuditLog(actor=email, action=action, entity="user"))
            await session.commit()
    except Exception as exc:  # noqa: BLE001 - CLI must explain the failure
        print(f"Could not update the database: {exc}", file=sys.stderr)
        print("Have you run 'alembic upgrade head' with DATABASE_URL set?", file=sys.stderr)
        return 2

    print(f"Owner account ready for {email} ({action}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(run(parse_args())))
