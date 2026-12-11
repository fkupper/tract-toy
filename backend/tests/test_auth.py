import jwt
import pytest
from fastapi.testclient import TestClient

from app.auth import ALGORITHM, SECRET_KEY
from app.database import Base, SessionLocal, engine
from app.main import app
from app.models import Finisher, User

client = TestClient(app)


@pytest.fixture(autouse=True)
def users():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with SessionLocal.begin() as session:
        session.add_all([Finisher(id="FIN-1", name="Acme"), Finisher(id="FIN-2")])
        session.flush()
        session.add(User(id=1, finisher_id="FIN-1", name="Acme user"))
        session.add(User(id=2, finisher_id="FIN-2", name="FIN-2 user"))


def test_lists_every_user_with_their_finisher():
    response = client.get("/users")

    assert response.status_code == 200
    assert response.json() == [
        {"id": 1, "name": "Acme user", "finisher_name": "Acme"},
        {"id": 2, "name": "FIN-2 user", "finisher_name": "FIN-2"},
    ]


def test_signing_in_returns_a_token_for_the_picked_user():
    response = client.post("/sessions", json={"user_id": 2})

    assert response.status_code == 201
    body = response.json()
    claims = jwt.decode(body.pop("token"), SECRET_KEY, algorithms=[ALGORITHM])
    assert claims == {"sub": "2"}
    assert body == {"user_name": "FIN-2 user", "finisher_name": "FIN-2"}


def test_signing_in_as_an_unknown_user_returns_404():
    response = client.post("/sessions", json={"user_id": 999})

    assert response.status_code == 404
    assert "token" not in response.json()
