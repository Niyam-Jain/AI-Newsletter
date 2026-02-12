"""Topic schemas."""
from pydantic import BaseModel
from typing import Optional


class TopicResponse(BaseModel):
    """Schema for topic response."""

    id: int
    name: str
    slug: str
    description: Optional[str] = None
    is_active: bool

    model_config = {"from_attributes": True}
