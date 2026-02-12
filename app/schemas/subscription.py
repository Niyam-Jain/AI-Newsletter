"""Subscription schemas."""
from pydantic import BaseModel, EmailStr, validator
from datetime import datetime
from typing import List


class SubscriptionCreate(BaseModel):
    """Schema for creating a subscription."""

    name: str  # User's name
    email: EmailStr
    topic_slugs: List[str]  # List of topic slugs to subscribe to
    frequency: str = "daily"  # 'daily' or 'weekly'

    @validator("frequency")
    def validate_frequency(cls, v):
        if v not in ["daily", "weekly"]:
            raise ValueError("Frequency must be 'daily' or 'weekly'")
        return v

    @validator("topic_slugs")
    def validate_topic_slugs(cls, v):
        if not v:
            raise ValueError("At least one topic must be selected")
        return v


class SubscriptionResponse(BaseModel):
    """Schema for subscription response."""

    id: int
    user_id: int
    topic_id: int
    frequency: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class UnsubscribeRequest(BaseModel):
    """Schema for unsubscribe request."""

    token: str
    topic_slug: str
