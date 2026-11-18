from collections import defaultdict, deque
import time
from typing import Annotated
import uuid

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
import jwt
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_PREFIX}/auth/login")

# shortcut: per-process only, stale IP buckets never pruned; use shared store at scale.
_LOGIN_ATTEMPTS: dict[str, deque[float]] = defaultdict(deque)
LOGIN_MAX_ATTEMPTS = 10
LOGIN_WINDOW_SECONDS = 60.0


def rate_limit_login(request: Request) -> None:
    client_ip = request.client.host if request.client else "unknown"
    now = time.monotonic()
    bucket = _LOGIN_ATTEMPTS[client_ip]

    while bucket and now - bucket[0] > LOGIN_WINDOW_SECONDS:
        bucket.popleft()

    if len(bucket) >= LOGIN_MAX_ATTEMPTS:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many login attempts. Try again later.",
            headers={"Retry-After": str(int(LOGIN_WINDOW_SECONDS))},
        )
    bucket.append(now)


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = decode_access_token(token)
        sub = payload.get("sub")
        if sub is None:
            raise credentials_exception
        user_id = uuid.UUID(sub)
    except (jwt.InvalidTokenError, ValueError) as exc:
        raise credentials_exception from exc

    user = db.get(User, user_id)
    if user is None or not user.is_active:
        raise credentials_exception
    return user
