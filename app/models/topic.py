"""Topic model."""
from sqlalchemy import Column, Integer, String, Text, Boolean
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin


class Topic(Base, TimestampMixin):
    """Topic model for newsletter categories."""

    __tablename__ = "topics"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, index=True, nullable=False)
    slug = Column(String(100), unique=True, index=True, nullable=False)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)

    # RSS feed URLs (JSON array stored as text, or use JSON type for PostgreSQL)
    rss_feeds = Column(Text, nullable=True)  # JSON array of RSS feed URLs

    # News API query parameters
    news_api_query = Column(String(255), nullable=True)  # Query string for News API

    # Relationships
    subscriptions = relationship("Subscription", back_populates="topic", cascade="all, delete-orphan")
    newsletter_runs = relationship("NewsletterRun", back_populates="topic", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Topic(id={self.id}, name={self.name})>"
