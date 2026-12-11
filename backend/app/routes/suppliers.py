"""The supplier routes. The rules are in specs/03-toys-trace.md and 04-flags-exposure.md."""

from fastapi import APIRouter, HTTPException

from app.schemas import ErrorMessage, SupplierItem
from app.services.finisher_service import FinisherServiceDep

router = APIRouter(tags=["suppliers"])


@router.get("/suppliers")
def list_suppliers(service: FinisherServiceDep) -> list[SupplierItem]:
    flagged = service.flagged_supplier_ids()
    return [
        SupplierItem(
            id=supplier.id,
            name=supplier.name,
            hq_country=supplier.hq_country,
            toy_count=toy_count,
            flagged=supplier.id in flagged,
        )
        for supplier, toy_count in service.suppliers_with_toy_count()
    ]


@router.post(
    "/suppliers/{supplier_id}/flag",
    status_code=204,
    responses={404: {"model": ErrorMessage}},
)
def flag_supplier(supplier_id: str, service: FinisherServiceDep) -> None:
    if not service.flag_supplier(supplier_id):
        raise HTTPException(404, "Supplier not found")
