"""Picking a user and signing them in. The rules are in specs/02-auth-isolation.md."""

import os

import jwt
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from sqlalchemy import select

from app.database import SessionDep
from app.models import Finisher, User

# The default is public, so it is for local use only. HS256 needs at least 32 bytes.
SECRET_KEY = os.environ.get("SECRET_KEY", "local-development-key-do-not-deploy")
ALGORITHM = "HS256"

router = APIRouter(tags=["auth"])


class UserOption(BaseModel):
    id: int
    name: str
    finisher_name: str


class SignIn(BaseModel):
    user_id: int


class SignedIn(BaseModel):
    token: str
    user_name: str
    finisher_name: str


class ErrorMessage(BaseModel):
    detail: str


@router.get("/users")
def list_users(session: SessionDep) -> list[UserOption]:
    """Everyone who can be picked on the sign-in screen (R15)."""
    rows = session.execute(select(User, Finisher).join(Finisher).order_by(User.id))
    return [
        UserOption(id=user.id, name=user.name, finisher_name=display_name(finisher))
        for user, finisher in rows
    ]


@router.post("/sessions", status_code=201, responses={404: {"model": ErrorMessage}})
def sign_in(body: SignIn, session: SessionDep) -> SignedIn:
    row = session.execute(
        select(User, Finisher).join(Finisher).where(User.id == body.user_id)
    ).one_or_none()
    if row is None:
        raise HTTPException(404, "User not found")

    user, finisher = row
    return SignedIn(
        token=create_token(user),
        user_name=user.name,
        finisher_name=display_name(finisher),
    )


def create_token(user: User) -> str:
    # Only the user ID: the finisher is always looked up, never trusted from outside.
    # JWT requires the subject to be a string.
    return jwt.encode({"sub": str(user.id)}, SECRET_KEY, algorithm=ALGORITHM)


def display_name(finisher: Finisher) -> str:
    """A finisher's name can be empty in the CSV (R8), but its ID never is."""
    return finisher.name or finisher.id
