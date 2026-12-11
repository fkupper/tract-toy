import os
import tempfile
from pathlib import Path

# Must run before anything imports the app: the engine is created at import time.
_tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
os.environ["DATABASE_URL"] = f"sqlite:///{(Path(_tmp.name) / 'test.db').as_posix()}"

import pytest
from fastapi.testclient import TestClient

from app.services.token_service import create_token
from app.database.connection import Base, SessionLocal, engine
from app.main import app
from app.database.models import (
    BillOfMaterials,
    Factory,
    Finisher,
    Part,
    PartSource,
    Supplier,
    Toy,
    User,
)

# Two finishers that share a toy code:
#
#   FIN-1  id 1  TOY-B  PRT-2
#          id 2  TOY-A  PRT-1, PRT-2
#   FIN-2  id 3  TOY-A  PRT-1
#
#   PRT-1  FAC-1 (SUP-1) or FAC-2 (SUP-2)
#   PRT-2  FAC-3 (SUP-2), which has no address
#
# So SUP-2 makes both parts of TOY-A, and SUP-3 makes nothing.
DATA = [
    [Finisher(id="FIN-1", name="One"), Finisher(id="FIN-2", name="Two")],
    [
        User(id=1, finisher_id="FIN-1", name="One user"),
        User(id=2, finisher_id="FIN-2", name="Two user"),
        User(id=3, finisher_id="FIN-1", name="One colleague"),
    ],
    [Supplier(id=f"SUP-{n}", name=f"Supplier {n}", hq_country="Japan") for n in (1, 2, 3)],
    [
        Factory(
            id="FAC-1", supplier_id="SUP-1", name="Plant 1",
            address_line="1 Road", city="Hanoi", country="Vietnam",
        ),
        Factory(
            id="FAC-2", supplier_id="SUP-2", name="Plant 2",
            address_line="2 Road", city="Pune", country="India",
        ),
        Factory(id="FAC-3", supplier_id="SUP-2", name="Plant 3", country="India"),
    ],
    [Part(id="PRT-1", name="Wheel"), Part(id="PRT-2", name="Axle")],
    [
        PartSource(part_id="PRT-1", factory_id="FAC-1", unit_cost_cents=440),
        PartSource(part_id="PRT-1", factory_id="FAC-2", unit_cost_cents=418),
        PartSource(part_id="PRT-2", factory_id="FAC-3", unit_cost_cents=None),
    ],
    [
        Toy(
            id=1, finisher_id="FIN-1", toy_code="TOY-B", name=None,
            retail_price_cents=None, units_per_year=None,
        ),
        Toy(
            id=2, finisher_id="FIN-1", toy_code="TOY-A", name="Car",
            retail_price_cents=1000, units_per_year=10,
        ),
        Toy(
            id=3, finisher_id="FIN-2", toy_code="TOY-A", name="Car",
            retail_price_cents=2000, units_per_year=20,
        ),
    ],
    [
        BillOfMaterials(toy_id=1, part_id="PRT-2", quantity=2),
        BillOfMaterials(toy_id=2, part_id="PRT-1", quantity=4),
        BillOfMaterials(toy_id=2, part_id="PRT-2", quantity=None),
        BillOfMaterials(toy_id=3, part_id="PRT-1", quantity=4),
    ],
]  # fmt: skip


@pytest.fixture
def two_finishers():
    """Replaces the database with the data above."""
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with SessionLocal.begin() as session:
        for rows in DATA:
            for row in rows:
                session.merge(row)  # copies, so that DATA can be used again
            session.flush()


def signed_in(user_id: int) -> TestClient:
    token = create_token(User(id=user_id))
    return TestClient(app, headers={"Authorization": f"Bearer {token}"})


@pytest.fixture
def fin_1(two_finishers) -> TestClient:
    return signed_in(1)


@pytest.fixture
def fin_2(two_finishers) -> TestClient:
    return signed_in(2)
