from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, HttpUrl


# ---------- Application schemas ----------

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
        from_attributes = True


# ---------- Auth/User schemas ----------

class UserCreate(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
