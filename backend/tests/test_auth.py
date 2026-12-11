import jwt
import pytest
from fastapi.testclient import TestClient

from app.services.token_service import ALGORITHM, SECRET_KEY, create_token
from app.database.connection import Base, SessionLocal, engine
from app.main import app
from app.database.models import Finisher, User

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


PUBLIC = {("get", "/users"), ("post", "/sessions"), ("get", "/health")}
ROUTES = [
    (method, path)
    for path, methods in app.openapi()["paths"].items()
    for method in methods
]


def test_only_the_expected_routes_are_public():
    """Covers every route in the app, so a new one can't be left open by accident."""
    good = create_token(User(id=1))
    bad_tokens = {
        "not a token": "abc",
        "altered": good[:-5] + ("AAAAA" if good[-5:] != "AAAAA" else "BBBBB"),
        "signed with another key": jwt.encode({"sub": "1"}, "x" * 32, ALGORITHM),
        "unsigned": jwt.encode({"sub": "1"}, None, "none"),
        "without a user": jwt.encode({}, SECRET_KEY, ALGORITHM),
        "of a user that does not exist": create_token(User(id=999)),
    }
    protected = [route for route in ROUTES if route not in PUBLIC]
    assert protected and PUBLIC <= set(ROUTES)

    for method, path in protected:
        url = path.replace("{toy_id}", "1")
        assert client.request(method, url).status_code == 401, f"no token: {path}"
        for problem, token in bad_tokens.items():
            headers = {"Authorization": f"Bearer {token}"}
            response = client.request(method, url, headers=headers)
            assert response.status_code == 401, f"token {problem}: {path}"
        headers = {"Authorization": f"Bearer {good}"}
        assert client.request(method, url, headers=headers).status_code != 401
