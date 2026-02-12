"""Email log model."""
from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin


class EmailLog(Base, TimestampMixin):
    """Email log model to track email delivery status."""

    __tablename__ = "email_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    newsletter_run_id = Column(Integer, ForeignKey("newsletter_runs.id", ondelete="CASCADE"), nullable=False)

    # Email details
    recipient_email = Column(String(255), nullable=False)
    subject = Column(String(255), nullable=False)

    # Delivery status: 'pending', 'sent', 'failed', 'bounced'
    status = Column(String(20), default="pending", nullable=False)

    # Provider-specific message ID
    provider_message_id = Column(String(255), nullable=True)

    # Error details if failed
    error_message = Column(Text, nullable=True)

    # When email was sent
    sent_at = Column(DateTime, nullable=True)

    # Relationships
    user = relationship("User", back_populates="email_logs")
    newsletter_run = relationship("NewsletterRun", back_populates="email_logs")

    def __repr__(self):
        return f"<EmailLog(id={self.id}, recipient={self.recipient_email}, status={self.status})>"
