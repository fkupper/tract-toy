"""Creates and checks sign-in tokens. The rules are in specs/02-auth-isolation.md."""

import os
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.database.connection import DbSession
from app.database.models import User

# The default is public, so it is for local use only. HS256 needs at least 32 bytes.
SECRET_KEY = os.environ.get("SECRET_KEY", "local-development-key-do-not-deploy")
ALGORITHM = "HS256"


def create_token(user: User) -> str:
    # Only the user ID: the finisher is always looked up, never trusted from outside.
    # JWT requires the subject to be a string.
    return jwt.encode({"sub": str(user.id)}, SECRET_KEY, algorithm=ALGORITHM)


# Reads "Authorization: Bearer <token>", and returns 401 if it is missing (R16).
bearer = HTTPBearer()


def get_finisher_id(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer)],
    db: DbSession,
) -> str:
    """The signed-in user's finisher: the only place a route may get it from."""
    try:
        claims = jwt.decode(
            credentials.credentials,
            SECRET_KEY,
            algorithms=[ALGORITHM],
            options={"require": ["sub"]},
        )
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid token")

    user = db.get(User, int(claims["sub"]))
    if user is None:
        raise HTTPException(401, "Invalid token")
    return user.finisher_id


# Use as a route parameter type, like DbSession.
FinisherIdDep = Annotated[str, Depends(get_finisher_id)]
