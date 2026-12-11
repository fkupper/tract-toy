import pytest
from sqlalchemy import func, select

from app.database.connection import Base, SessionLocal, engine
from app.commands.importer.__main__ import DEFAULT_FOLDER
from app.commands.importer.load import run_import
from app.database.models import BillOfMaterials, Finisher, Flag, PartSource, Toy, User


@pytest.fixture(autouse=True)
def tables():
    Base.metadata.create_all(engine)


def test_importing_twice_gives_the_row_counts_in_the_spec():
    for _ in range(2):
        with SessionLocal.begin() as session:
            report = run_import(session, DEFAULT_FOLDER)

    with SessionLocal() as session:
        counts = {
            table.name: session.scalar(select(func.count()).select_from(table))
            for table in Base.metadata.sorted_tables
        }
    assert counts == {
        "finishers": 8,
        "users": 8,
        "suppliers": 50,
        "factories": 232,
        "parts": 400,
        "part_sources": 422,
        "toys": 305,
        "bill_of_materials": 10_648,
        "flags": 0,
    }
    assert report.problems == []

    with SessionLocal() as session:
        finisher_ids = set(session.scalars(select(Finisher.id)))
        assert set(session.scalars(select(User.finisher_id))) == finisher_ids


def test_importing_again_removes_flags(fin_1):
    fin_1.post("/suppliers/SUP-1/flag")
    with SessionLocal() as session:
        assert session.scalar(select(func.count()).select_from(Flag)) == 1

    with SessionLocal.begin() as session:
        run_import(session, DEFAULT_FOLDER)

    with SessionLocal() as session:
        assert session.scalar(select(func.count()).select_from(Flag)) == 0


# A small dataset with one valid chain (FIN-1, SUP-1, FAC-1, PRT-1, TOY-1) plus bad rows.
BROKEN_FILES = {
    "finishers.csv": """\
finisher_id,finisher_name,hq_country
FIN-1,,Denmark
,No ID,Denmark
FIN-1,Again,Denmark
""",
    "suppliers.csv": """\
supplier_id,supplier_name,hq_country
SUP-1,Orient,Poland
""",
    "factories.csv": """\
factory_id,supplier_id,factory_name,address_line,city,country
FAC-1,SUP-1,Plant,,,Vietnam
FAC-2,SUP-9,Plant,,,Vietnam
FAC-3,SUP-1,Plant,,,Vietnam
""",
    "parts.csv": """\
part_id,part_name,supplier_id,factory_id,unit_cost_usd
PRT-1,wheel,SUP-1,FAC-1,1.234
PRT-2,axle,SUP-9,FAC-1,1
PRT-3,door,,FAC-1,1
PRT-4,roof,SUP-9,FAC-2,1
PRT-2,axle,SUP-1,FAC-1,3
PRT-2,rod,SUP-1,FAC-3,2
""",
    "toys.csv": """\
toy_id,toy_name,finisher_id,retail_price_usd,units_per_year
TOY-1,Car,FIN-1,-5,NaN
TOY-2,Extra,FIN-1,5,100,extra
TOY-3,Short,FIN-1
TOY-4,Boat,FIN-9,5,100
TOY-1,Car,FIN-1,5,100
""",
    "bill_of_materials.csv": """\
toy_id,part_id,quantity
TOY-1,PRT-1,0
TOY-1,PRT-9,1
TOY-4,PRT-4,1
TOY-1,PRT-1,4
""",
}


def test_bad_rows_are_reported(tmp_path):
    for name, content in BROKEN_FILES.items():
        (tmp_path / name).write_text(content, encoding="utf-8")

    with SessionLocal.begin() as session:
        report = run_import(session, tmp_path)

    found = {(p.row.file, p.row.line_number, p.reason, p.action) for p in report.problems}
    assert found == {
        ("finishers.csv", 2, "R8: finisher_name is empty", "kept"),
        ("finishers.csv", 3, "R8: finisher_id is empty", "discarded"),
        ("finishers.csv", 4, "R7: finisher_id FIN-1 already on line 2", "discarded"),
        ("parts.csv", 6, "R7: part_id PRT-2 and factory_id FAC-1 already on line 3", "discarded"),
        ("parts.csv", 7, "R7: PRT-2 is already named 'axle', so part_name 'rod' is ignored", "kept"),
        ("toys.csv", 6, "R7: toy_id TOY-1 and finisher_id FIN-1 already on line 2", "discarded"),
        ("bill_of_materials.csv", 5, "R7: toy_id TOY-1 and part_id PRT-1 already on line 2", "discarded"),
        ("factories.csv", 3, "R6: supplier_id SUP-9 does not exist in suppliers.csv", "discarded"),
        ("parts.csv", 5, "R6: factory_id FAC-2 was discarded from factories.csv", "discarded"),
        ("toys.csv", 5, "R6: finisher_id FIN-9 does not exist in finishers.csv", "discarded"),
        ("bill_of_materials.csv", 3, "R6: part_id PRT-9 does not exist in parts.csv", "discarded"),
        ("bill_of_materials.csv", 4, "R6: toy_id TOY-4 was discarded from toys.csv, part_id PRT-4 was discarded from parts.csv", "discarded"),
        ("parts.csv", 2, "R8: unit_cost_usd '1.234' is not a number above zero with up to two decimals", "kept"),
        ("parts.csv", 3, "R4: supplier_id 'SUP-9' does not own FAC-1, used SUP-1", "fixed"),
        ("parts.csv", 4, "R4: supplier_id '' does not own FAC-1, used SUP-1", "fixed"),
        ("toys.csv", 2, "R8: retail_price_usd '-5' is not a number above zero with up to two decimals", "kept"),
        ("toys.csv", 2, "R8: units_per_year 'NaN' is not a whole number above zero", "kept"),
        ("toys.csv", 3, "R8: row has 6 columns, expected 5", "discarded"),
        ("toys.csv", 4, "R8: row has 3 columns, expected 5", "discarded"),
        ("bill_of_materials.csv", 2, "R8: quantity '0' is not a whole number above zero", "kept"),
    }  # fmt: skip

    # Discarded rows are saved as they were, and files of an earlier import are removed.
    discarded = tmp_path / "output" / "discarded"
    discarded.mkdir(parents=True)
    (discarded / "suppliers_discarded.csv").touch()
    report.write(tmp_path / "output")
    assert {file.name for file in discarded.iterdir()} == {
        "finishers_discarded.csv",
        "factories_discarded.csv",
        "parts_discarded.csv",
        "toys_discarded.csv",
        "bill_of_materials_discarded.csv",
    }
    lines = (discarded / "toys_discarded.csv").read_text("utf-8-sig").splitlines()
    assert lines[:2] == [
        "line_number,reason,toy_id,toy_name,finisher_id,retail_price_usd,units_per_year",
        '3,"R8: row has 6 columns, expected 5",TOY-2,Extra,FIN-1,5,100,extra',
    ]

    # Bad values never hide the link between a toy and a supplier.
    with SessionLocal() as session:
        assert session.scalars(select(Finisher.name)).all() == [None]
        assert session.scalars(select(User.name)).all() == ["FIN-1 user"]
        assert session.scalars(select(Toy.toy_code)).all() == ["TOY-1"]
        assert session.scalars(select(PartSource.unit_cost_cents)).all() == [None, 100, 100, 200]
        assert session.scalars(select(BillOfMaterials.quantity)).all() == [None]
