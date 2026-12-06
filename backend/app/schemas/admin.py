from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.user import UserRole


class OrganizationCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=160)
    slug: str = Field(..., min_length=2, max_length=80, pattern=r"^[a-z0-9-]+$")
    industry: str = Field(default="Manufacturing", min_length=2, max_length=100)
    default_currency: str = Field(default="USD", min_length=3, max_length=8)


class OrganizationUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=160)
    industry: str | None = Field(default=None, min_length=2, max_length=100)
    default_currency: str | None = Field(default=None, min_length=3, max_length=8)
    is_active: bool | None = None


class OrganizationDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    slug: str
    industry: str
    default_currency: str
    is_active: bool
    created_at: datetime


class UserCreate(BaseModel):
    organization_id: UUID | None = None
    email: str = Field(..., min_length=3, max_length=255)
    full_name: str = Field(..., min_length=2, max_length=160)
    password: str = Field(..., min_length=8, max_length=128)
    role: UserRole
    department: str = Field(default="Procurement", min_length=2, max_length=100)


class UserUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=160)
    role: UserRole | None = None
    department: str | None = Field(default=None, min_length=2, max_length=100)
    is_active: bool | None = None


class UserDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    email: str
    full_name: str
    role: UserRole
    department: str
    is_active: bool
    created_at: datetime
