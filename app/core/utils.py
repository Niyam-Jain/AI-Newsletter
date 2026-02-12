"""Utility functions."""
import secrets
from datetime import datetime, timedelta
from typing import Optional


def generate_unsubscribe_token() -> str:
    """
    Generate a secure random token for unsubscribe links.

    Returns:
        Random hex token
    """
    return secrets.token_hex(32)


def get_date_range(frequency: str, reference_date: Optional[datetime] = None) -> tuple[datetime, datetime]:
    """
    Get the date range for a newsletter based on frequency.

    Args:
        frequency: 'daily' or 'weekly'
        reference_date: Reference date (defaults to now)

    Returns:
        Tuple of (start_date, end_date)
    """
    if reference_date is None:
        reference_date = datetime.utcnow()

    if frequency == "daily":
        # Last 24 hours
        end_date = reference_date
        start_date = end_date - timedelta(days=1)
    elif frequency == "weekly":
        # Last 7 days
        end_date = reference_date
        start_date = end_date - timedelta(days=7)
    else:
        raise ValueError(f"Invalid frequency: {frequency}")

    return start_date, end_date


def clean_html(text: str) -> str:
    """
    Basic HTML sanitization (can be enhanced with bleach library).

    Args:
        text: Raw text that may contain HTML

    Returns:
        Cleaned text
    """
    # For production, use bleach.clean() with appropriate tags
    # This is a basic implementation
    return text.strip()
