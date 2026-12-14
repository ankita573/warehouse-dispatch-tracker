from sqlalchemy import Column, Date, Integer, String

from app.database import Base


class Shipment(Base):
    __tablename__ = "shipments"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    shipment_number = Column(String, nullable=False)
    dispatch_date = Column(Date, nullable=False)
    status = Column(String, nullable=False, default="Pending")
