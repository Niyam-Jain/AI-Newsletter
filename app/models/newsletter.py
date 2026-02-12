"""Newsletter run and item models."""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin


class NewsletterRun(Base, TimestampMixin):
    """Newsletter run model - represents a single newsletter generation for a topic."""

    __tablename__ = "newsletter_runs"

    id = Column(Integer, primary_key=True, index=True)
    topic_id = Column(Integer, ForeignKey("topics.id", ondelete="CASCADE"), nullable=False)

    # Frequency: 'daily' or 'weekly'
    frequency = Column(String(20), nullable=False)

    # Run status: 'pending', 'processing', 'completed', 'failed'
    status = Column(String(20), default="pending", nullable=False)

    # Time period covered by this newsletter
    period_start = Column(DateTime, nullable=False)
    period_end = Column(DateTime, nullable=False)

    # Generated newsletter content
    subject_line = Column(String(255), nullable=True)
    introduction = Column(Text, nullable=True)
    html_content = Column(Text, nullable=True)

    # Error message if failed
    error_message = Column(Text, nullable=True)

    # Relationships
    topic = relationship("Topic", back_populates="newsletter_runs")
    items = relationship("NewsletterItem", back_populates="newsletter_run", cascade="all, delete-orphan")
    email_logs = relationship("EmailLog", back_populates="newsletter_run", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<NewsletterRun(id={self.id}, topic_id={self.topic_id}, status={self.status})>"


class NewsletterItem(Base, TimestampMixin):
    """Newsletter item model - individual news article in a newsletter."""

    __tablename__ = "newsletter_items"

    id = Column(Integer, primary_key=True, index=True)
    newsletter_run_id = Column(Integer, ForeignKey("newsletter_runs.id", ondelete="CASCADE"), nullable=False)

    # Article details
    title = Column(String(500), nullable=False)
    url = Column(Text, nullable=False)
    source = Column(String(255), nullable=True)
    published_at = Column(DateTime, nullable=True)

    # Original content
    description = Column(Text, nullable=True)
    content = Column(Text, nullable=True)

    # Ranking score
    rank_score = Column(Float, nullable=True)

    # LLM-generated summary
    summary = Column(Text, nullable=True)
    why_matters = Column(Text, nullable=True)

    # Display order in newsletter
    display_order = Column(Integer, nullable=False)

    # Relationships
    newsletter_run = relationship("NewsletterRun", back_populates="items")

    def __repr__(self):
        return f"<NewsletterItem(id={self.id}, title={self.title[:50]})>"
