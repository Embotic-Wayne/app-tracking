from datetime import date
from typing import Optional
from pydantic import BaseModel, HttpUrl


class ApplicationBase(BaseModel):
    company: str
    role: str
    status: str = "applied"
    link: Optional[HttpUrl] = None
    notes: Optional[str] = None
    date_applied: date


class ApplicationCreate(ApplicationBase):
    pass


class ApplicationUpdate(BaseModel):
    company: Optional[str] = None
    role: Optional[str] = None
    status: Optional[str] = None
    link: Optional[HttpUrl] = None
    notes: Optional[str] = None
    date_applied: Optional[date] = None


class ApplicationOut(ApplicationBase):
    id: int

    class Config:
        from_attributes = True  # allows converting SQLAlchemy -> Pydantic
