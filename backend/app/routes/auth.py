"""The sign-in routes. The rules are in specs/02-auth-isolation.md."""

from fastapi import APIRouter, HTTPException
from sqlalchemy import select

from app.database.connection import DbSession
from app.database.models import Finisher, User
from app.schemas import ErrorMessage, SignedIn, SignIn, UserOption
from app.services.token_service import create_token

router = APIRouter(tags=["auth"])


@router.get("/users")
def list_users(db: DbSession) -> list[UserOption]:
    """Everyone who can be picked on the sign-in screen (R15)."""
    rows = db.execute(select(User, Finisher).join(Finisher).order_by(User.id))
    return [
        UserOption(id=user.id, name=user.name, finisher_name=display_name(finisher))
        for user, finisher in rows
    ]


@router.post("/sessions", status_code=201, responses={404: {"model": ErrorMessage}})
def sign_in(body: SignIn, db: DbSession) -> SignedIn:
    row = db.execute(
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


def display_name(finisher: Finisher) -> str:
    """A finisher's name can be empty in the CSV (R8), but its ID never is."""
    return finisher.name or finisher.id
