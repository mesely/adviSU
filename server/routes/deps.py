"""What: request authorization shared by every route module.
Used by: main.py and routes/*.
Notes: roles come from the signed token only; nothing here trusts the URL or the body.
"""

from __future__ import annotations

from fastapi import HTTPException, Request

from modules.auth import AuthenticationError, Principal, bearer_token, verify_token


def principal(request: Request) -> Principal:
    try:
        return verify_token(bearer_token(request.headers.get("authorization")))
    except AuthenticationError as exc:
        raise HTTPException(status_code=401, detail="Authentication required") from exc


def authorize_user(request: Request, username: str) -> Principal:
    current = principal(request)
    if current.role != "admin" and current.username != username:
        raise HTTPException(status_code=403, detail="Access denied")
    return current


def authorize_admin(request: Request) -> Principal:
    current = principal(request)
    if current.role != "admin":
        raise HTTPException(status_code=403, detail="Administrator access required")
    return current
