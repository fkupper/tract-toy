"""The toy routes. The rules are in specs/03-toys-trace.md."""

from collections import defaultdict

from fastapi import APIRouter, HTTPException

from app.database.models import Toy
from app.schemas import ErrorMessage, PartItem, SourceItem, ToyDetail, ToyItem
from app.services.finisher_service import FinisherService, FinisherServiceDep

router = APIRouter(tags=["toys"])


@router.get("/toys")
def list_toys(service: FinisherServiceDep) -> list[ToyItem]:
    return [ToyItem(**toy_fields(toy)) for toy in service.toys()]


@router.get("/toys/{toy_id}", responses={404: {"model": ErrorMessage}})
def get_toy(toy_id: int, service: FinisherServiceDep) -> ToyDetail:
    toy = service.find_toy(toy_id)
    if toy is None:
        raise HTTPException(404, "Toy not found")
    return ToyDetail(**toy_fields(toy), parts=part_items(toy, service))


def toy_fields(toy: Toy) -> dict:
    return {
        "id": toy.id,
        "toy_code": toy.toy_code,
        "name": toy.name,
        "retail_price_cents": toy.retail_price_cents,
        "units_per_year": toy.units_per_year,
    }


def part_items(toy: Toy, service: FinisherService) -> list[PartItem]:
    sources: dict[str, list[SourceItem]] = defaultdict(list)
    for source, factory, supplier in service.sources_of(toy):
        sources[source.part_id].append(
            SourceItem(
                supplier_id=supplier.id,
                supplier_name=supplier.name,
                factory_id=factory.id,
                factory_name=factory.name,
                address_line=factory.address_line,
                city=factory.city,
                country=factory.country,
                unit_cost_cents=source.unit_cost_cents,
            )
        )

    return [
        PartItem(
            part_id=part.id, name=part.name, quantity=quantity, sources=sources[part.id]
        )
        for part, quantity in service.parts_of(toy)
    ]
