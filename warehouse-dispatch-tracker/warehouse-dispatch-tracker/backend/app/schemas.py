from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class ShipmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    shipment_number: str
    dispatch_date: date
    status: str
    # Calculated on every request (never stored in the database)
    delay_status: str
    is_delayed: bool
    days_delayed: int
    delay_message: str


class StatusUpdateRequest(BaseModel):
    id: int = Field(..., gt=0, description="Shipment ID (positive integer)")
    status: str = Field(..., min_length=1, description="Pending, Dispatched or Delivered")


class StatusUpdateResponse(BaseModel):
    success: bool
    message: str
    shipment: ShipmentOut
