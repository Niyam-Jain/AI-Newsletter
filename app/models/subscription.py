"""Subscription model."""
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin


class Subscription(Base, TimestampMixin):
    """Subscription model linking users to topics with frequency preferences."""

    __tablename__ = "subscriptions"
    __table_args__ = (
        UniqueConstraint("user_id", "topic_id", name="uix_user_topic"),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    topic_id = Column(Integer, ForeignKey("topics.id", ondelete="CASCADE"), nullable=False)

    # Frequency: 'daily' or 'weekly'
    frequency = Column(String(20), default="daily", nullable=False)

    is_active = Column(Boolean, default=True, nullable=False)

    # Relationships
    user = relationship("User", back_populates="subscriptions")
    topic = relationship("Topic", back_populates="subscriptions")

    def __repr__(self):
        return f"<Subscription(user_id={self.user_id}, topic_id={self.topic_id}, frequency={self.frequency})>"
