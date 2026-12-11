"""Tests for specs/04-flags-exposure.md. The data is described in conftest.py."""

import pytest
from conftest import signed_in
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from app.database.connection import SessionLocal
from app.database.models import Flag


def flag(client, supplier_id):
    response = client.post(f"/suppliers/{supplier_id}/flag")
    assert response.status_code == 204


def affected(client):
    """By database ID, checking that the list and the detail agree."""
    ids = set()
    for toy in client.get("/toys").json():
        detail = client.get(f"/toys/{toy['id']}").json()
        assert detail["affected"] == toy["affected"]
        if toy["affected"]:
            ids.add(toy["id"])
    return ids


def flagged(client):
    return {s["id"] for s in client.get("/suppliers").json() if s["flagged"]}


def marked_sources(client, toy_id):
    """Where the toy links to a flagged supplier: part -> factory -> supplier."""
    return {
        (part["part_id"], source["factory_id"], source["supplier_id"])
        for part in client.get(f"/toys/{toy_id}").json()["parts"]
        for source in part["sources"]
        if source["flagged"]
    }


def flag_count():
    with SessionLocal() as session:
        return session.scalar(select(func.count()).select_from(Flag))


def test_nothing_is_flagged_at_first(fin_1):
    assert flagged(fin_1) == set()
    assert affected(fin_1) == set()


def test_flagging_is_seen_by_every_user_of_the_finisher(fin_1):
    flag(fin_1, "SUP-1")

    colleague = signed_in(3)
    assert flagged(fin_1) == flagged(colleague) == {"SUP-1"}
    assert affected(fin_1) == affected(colleague) == {2}


def test_flagging_again_changes_nothing(fin_1):
    flag(fin_1, "SUP-1")
    flag(fin_1, "SUP-1")

    assert flag_count() == 1
    assert flagged(fin_1) == {"SUP-1"}


def test_the_database_rejects_a_second_active_flag(fin_1):
    flag(fin_1, "SUP-1")

    with pytest.raises(IntegrityError), SessionLocal.begin() as session:
        session.add(Flag(finisher_id="FIN-1", supplier_id="SUP-1"))


def test_flagging_a_supplier_that_does_not_exist_returns_404(fin_1):
    assert fin_1.post("/suppliers/SUP-999/flag").status_code == 404
    assert flag_count() == 0


def test_one_flagged_source_affects_the_toy_and_only_that_source_is_marked(fin_1):
    flag(fin_1, "SUP-1")

    # PRT-1, in TOY-A, can also come from SUP-2. TOY-B uses nothing from SUP-1.
    assert affected(fin_1) == {2}
    assert marked_sources(fin_1, 2) == {("PRT-1", "FAC-1", "SUP-1")}
    assert marked_sources(fin_1, 1) == set()


def test_every_part_from_the_flagged_supplier_is_marked(fin_1):
    flag(fin_1, "SUP-2")

    assert affected(fin_1) == {1, 2}
    assert marked_sources(fin_1, 2) == {
        ("PRT-1", "FAC-2", "SUP-2"),
        ("PRT-2", "FAC-3", "SUP-2"),
    }


def test_flagging_an_unused_supplier_affects_no_toys(fin_1):
    flag(fin_1, "SUP-3")

    assert flagged(fin_1) == {"SUP-3"}
    assert affected(fin_1) == set()


@pytest.mark.parametrize("user_id, other_id", [(1, 2), (2, 1)])
def test_flags_change_nothing_for_another_finisher(two_finishers, user_id, other_id):
    user, other = signed_in(user_id), signed_in(other_id)

    def everything(client):
        toys = client.get("/toys").json()
        details = [client.get(f"/toys/{toy['id']}").json() for toy in toys]
        return toys, details, client.get("/suppliers").json()

    before = everything(other)
    flag(user, "SUP-1")
    assert everything(other) == before

    # They can still flag the same supplier themselves.
    flag(other, "SUP-1")
    assert flagged(user) == flagged(other) == {"SUP-1"}
    assert flag_count() == 2
