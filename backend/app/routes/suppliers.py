"""The supplier routes. The rules are in specs/03-toys-trace.md."""

from fastapi import APIRouter

from app.schemas import SupplierItem
from app.services.finisher_service import FinisherServiceDep

router = APIRouter(tags=["suppliers"])


@router.get("/suppliers")
def list_suppliers(service: FinisherServiceDep) -> list[SupplierItem]:
    return [
        SupplierItem(
            id=supplier.id,
            name=supplier.name,
            hq_country=supplier.hq_country,
            toy_count=toy_count,
        )
        for supplier, toy_count in service.suppliers_with_toy_count()
    ]
