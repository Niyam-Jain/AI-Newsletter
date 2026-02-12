"""User schemas."""
from pydantic import BaseModel, EmailStr
from datetime import datetime


class UserCreate(BaseModel):
    """Schema for creating a new user."""

    email: EmailStr


class UserResponse(BaseModel):
    """Schema for user response."""

    id: int
    email: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}
