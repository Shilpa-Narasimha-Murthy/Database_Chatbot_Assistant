from sqlalchemy import Column, String
from pydantic import BaseModel, Field
from database import Base

# SQLAlchemy Model
class MasterData(Base):
    __tablename__ = "master data - india"

    # We need a primary key for SQLAlchemy. Using Work email ID as primary.
    # Note: If emails are not unique or are null, this might cause issues, 
    # but SQLAlchemy requires at least one primary_key=True column.
    work_email_id = Column("Work email ID", String(255), primary_key=True, index=True)
    
    sector = Column("Sector", String(255), nullable=True)
    name = Column("Name", String(255), nullable=True)
    designation = Column("Designation", String(255), nullable=True)
    brand = Column("Brand", String(255), nullable=True)
    phone_number = Column("Phone Number", String(255), nullable=True)
    personal_email_id = Column("Personal Email ID", String(255), nullable=True)
    location = Column("Location", String(255), nullable=True)

# Pydantic Models for FastAPI
class MasterDataBase(BaseModel):
    sector: str | None = None
    name: str | None = None
    designation: str | None = None
    brand: str | None = None
    phone_number: str | None = None
    personal_email_id: str | None = None
    location: str | None = None

class MasterDataCreate(MasterDataBase):
    work_email_id: str

class MasterDataUpdate(MasterDataBase):
    pass

class MasterDataInDB(MasterDataBase):
    work_email_id: str

    class Config:
        orm_mode = True
        from_attributes = True
        populate_by_name = True
