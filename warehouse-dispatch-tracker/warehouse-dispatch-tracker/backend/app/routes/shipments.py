import logging
from datetime import date
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Shipment
from app.schemas import ShipmentOut, StatusUpdateRequest, StatusUpdateResponse
from app.services.delay_service import (
    VALID_STATUSES,
    calculate_delay,
    get_current_date,
    normalize_status,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["shipments"])


def to_shipment_out(shipment: Shipment, today: date) -> ShipmentOut:
    delay = calculate_delay(shipment.status, shipment.dispatch_date, today)
    return ShipmentOut(
        id=shipment.id,
        shipment_number=shipment.shipment_number,
        dispatch_date=shipment.dispatch_date,
        status=shipment.status,
        **delay,
    )


@router.get("/shipments", response_model=List[ShipmentOut])
def get_shipments(db: Session = Depends(get_db)):
    """Return all shipments with freshly calculated delay information."""
    try:
        shipments = db.scalars(select(Shipment).order_by(Shipment.id)).all()
    except SQLAlchemyError:
        logger.exception("Database error while fetching shipments")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error while fetching shipments.",
        )
    today = get_current_date()  # one date for the whole response
    return [to_shipment_out(s, today) for s in shipments]


@router.post("/status-update", response_model=StatusUpdateResponse)
def update_status(payload: StatusUpdateRequest, db: Session = Depends(get_db)):
    """Update the status of one shipment."""
    new_status = normalize_status(payload.status)
    if new_status is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status '{payload.status}'. Allowed: {', '.join(VALID_STATUSES)}.",
        )

    try:
        shipment = db.get(Shipment, payload.id)
        if shipment is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Shipment with id {payload.id} not found.",
            )
        shipment.status = new_status
        db.commit()
        db.refresh(shipment)
    except HTTPException:
        raise
    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error while updating shipment")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error while updating the shipment.",
        )

    return StatusUpdateResponse(
        success=True,
        message=f"Shipment {shipment.shipment_number} updated to {new_status}.",
        shipment=to_shipment_out(shipment, get_current_date()),
    )
