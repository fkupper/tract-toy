"""Database tables (Doctrine: entities). The data model is described in the README.

Optional columns can be empty because the import keeps rows with bad values (R8).
"""

from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class Finisher(Base):
    __tablename__ = "finishers"

    id: Mapped[str] = mapped_column(primary_key=True)
    name: Mapped[str | None]
    hq_country: Mapped[str | None]


class User(Base):
    """Someone who works for one finisher. Seeded by the import (R14)."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    finisher_id: Mapped[str] = mapped_column(ForeignKey("finishers.id"))
    name: Mapped[str]


class Supplier(Base):
    __tablename__ = "suppliers"

    id: Mapped[str] = mapped_column(primary_key=True)
    name: Mapped[str | None]
    hq_country: Mapped[str | None]


class Factory(Base):
    __tablename__ = "factories"

    id: Mapped[str] = mapped_column(primary_key=True)
    supplier_id: Mapped[str] = mapped_column(ForeignKey("suppliers.id"))
    name: Mapped[str | None]
    address_line: Mapped[str | None]
    city: Mapped[str | None]
    country: Mapped[str | None]


class Part(Base):
    __tablename__ = "parts"

    id: Mapped[str] = mapped_column(primary_key=True)
    name: Mapped[str | None]


class PartSource(Base):
    """A factory that makes a part. The supplier is the factory's supplier (R4)."""

    __tablename__ = "part_sources"

    part_id: Mapped[str] = mapped_column(ForeignKey("parts.id"), primary_key=True)
    factory_id: Mapped[str] = mapped_column(ForeignKey("factories.id"), primary_key=True)
    unit_cost_cents: Mapped[int | None]


class Toy(Base):
    """One finisher's toy. Two finishers can use the same toy code (R5)."""

    __tablename__ = "toys"
    __table_args__ = (UniqueConstraint("finisher_id", "toy_code"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    finisher_id: Mapped[str] = mapped_column(ForeignKey("finishers.id"))
    toy_code: Mapped[str]
    name: Mapped[str | None]
    retail_price_cents: Mapped[int | None]
    units_per_year: Mapped[int | None]


class BillOfMaterials(Base):
    """A part used in a toy."""

    __tablename__ = "bill_of_materials"

    toy_id: Mapped[int] = mapped_column(ForeignKey("toys.id"), primary_key=True)
    part_id: Mapped[str] = mapped_column(ForeignKey("parts.id"), primary_key=True)
    quantity: Mapped[int | None]
