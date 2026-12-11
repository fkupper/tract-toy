"""Everything a signed-in user can see and do. The rules are in specs/02, 03 and 04.

Routes get this instead of the database and a finisher ID, so that they can't query
another finisher's data by accident. Queries for toys and flags must filter by
self.finisher_id (R17, R18, R19).
"""

from collections.abc import Sequence
from typing import Annotated

from fastapi import Depends
from sqlalchemy import Row, Select, func, select
from sqlalchemy.dialects.sqlite import insert

from app.database.connection import DbSession
from app.database.models import (
    BillOfMaterials,
    Factory,
    Flag,
    Part,
    PartSource,
    Supplier,
    Toy,
)
from app.services.token_service import FinisherIdDep


class FinisherService:
    def __init__(self, db: DbSession, finisher_id: FinisherIdDep):
        self.db = db
        self.finisher_id = finisher_id

    def toys(self) -> Sequence[Toy]:
        return self.db.scalars(
            select(Toy)
            .where(Toy.finisher_id == self.finisher_id)
            .order_by(Toy.toy_code)
        ).all()

    def find_toy(self, toy_id: int) -> Toy | None:
        """None if it doesn't exist, or if it is another finisher's (R18)."""
        return self.db.scalar(
            select(Toy).where(Toy.id == toy_id, Toy.finisher_id == self.finisher_id)
        )

    def parts_of(self, toy: Toy) -> Sequence[Row[tuple[Part, int | None]]]:
        """The toy's parts, each with its quantity."""
        return self.db.execute(
            select(Part, BillOfMaterials.quantity)
            .join(BillOfMaterials, BillOfMaterials.part_id == Part.id)
            .where(BillOfMaterials.toy_id == toy.id)
            .order_by(Part.id)
        ).all()

    def sources_of(self, toy: Toy) -> Sequence[Row[tuple[PartSource, Factory, Supplier]]]:
        """Every source of every part of the toy (R23)."""
        return self.db.execute(
            select(PartSource, Factory, Supplier)
            .join(Factory, Factory.id == PartSource.factory_id)
            .join(Supplier, Supplier.id == Factory.supplier_id)
            .join(BillOfMaterials, BillOfMaterials.part_id == PartSource.part_id)
            .where(BillOfMaterials.toy_id == toy.id)
            .order_by(Factory.id)
        ).all()

    def suppliers_with_toy_count(self) -> Sequence[Row[tuple[Supplier, int]]]:
        """All suppliers, with how many of the finisher's toys use each one (R24)."""
        links = self._toy_supplier_links().subquery()
        toy_count = func.count(links.c.toy_id)
        return self.db.execute(
            select(Supplier, toy_count)
            # Outer, so that suppliers no toy uses are listed too.
            .outerjoin(links, links.c.supplier_id == Supplier.id)
            .group_by(Supplier.id)
            .order_by(toy_count.desc(), Supplier.id)
        ).all()

    def flag_supplier(self, supplier_id: str) -> bool:
        """False if the supplier doesn't exist."""
        if self.db.get(Supplier, supplier_id) is None:
            return False

        # If it is already flagged, the unique index rejects the insert: do nothing.
        self.db.execute(
            insert(Flag)
            .values(finisher_id=self.finisher_id, supplier_id=supplier_id)
            .on_conflict_do_nothing()
        )
        self.db.commit()
        return True

    def flagged_supplier_ids(self) -> set[str]:
        return set(self.db.scalars(self._flagged_suppliers()))

    def affected_toy_ids(self) -> set[int]:
        """Toys with a part that has at least one source from a flagged supplier (R27)."""
        links = self._toy_supplier_links().subquery()
        return set(
            self.db.scalars(
                select(links.c.toy_id).where(
                    links.c.supplier_id.in_(self._flagged_suppliers())
                )
            )
        )

    def _flagged_suppliers(self) -> Select[tuple[str]]:
        return select(Flag.supplier_id).where(
            Flag.finisher_id == self.finisher_id, Flag.status == "active"
        )

    def _toy_supplier_links(self) -> Select[tuple[int, str]]:
        """Every pair of one of the finisher's toys and a supplier of any of its parts.

        A part with two sources links its toy to both suppliers. Distinct, because
        several parts of a toy can come from the same supplier.
        """
        return (
            select(Toy.id.label("toy_id"), Factory.supplier_id)
            .join(BillOfMaterials, BillOfMaterials.toy_id == Toy.id)
            .join(PartSource, PartSource.part_id == BillOfMaterials.part_id)
            .join(Factory, Factory.id == PartSource.factory_id)
            .where(Toy.finisher_id == self.finisher_id)
            .distinct()
        )


# Use as a route parameter type. FastAPI fills in the constructor's parameters.
FinisherServiceDep = Annotated[FinisherService, Depends()]
