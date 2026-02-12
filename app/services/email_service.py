"""Email service for sending newsletters using SendGrid."""
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Email, To, Content
from typing import Optional
import logging
from datetime import datetime
from app.core.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    """Service for sending emails via SendGrid."""

    def __init__(self):
        self.client = SendGridAPIClient(settings.SENDGRID_API_KEY)
        self.from_email = Email(settings.FROM_EMAIL, settings.FROM_NAME)

    def send_newsletter(
        self, recipient_email: str, subject: str, html_content: str
    ) -> tuple[bool, Optional[str], Optional[str]]:
        """
        Send a newsletter email to a recipient.

        Args:
            recipient_email: Recipient email address
            subject: Email subject line
            html_content: HTML content of the email

        Returns:
            Tuple of (success: bool, message_id: Optional[str], error: Optional[str])
        """
        try:
            to_email = To(recipient_email)
            content = Content("text/html", html_content)

            mail = Mail(
                from_email=self.from_email,
                to_emails=to_email,
                subject=subject,
                html_content=content
            )

            # Send email
            response = self.client.send(mail)

            if response.status_code in [200, 201, 202]:
                # Get message ID from headers if available
                message_id = response.headers.get("X-Message-Id", None)
                logger.info(f"Email sent successfully to {recipient_email} (status: {response.status_code})")
                return True, message_id, None
            else:
                error_msg = f"SendGrid returned status code {response.status_code}"
                logger.error(f"Failed to send email to {recipient_email}: {error_msg}")
                return False, None, error_msg

        except Exception as e:
            error_msg = str(e)
            logger.error(f"Error sending email to {recipient_email}: {error_msg}")
            return False, None, error_msg

    def send_test_email(self, recipient_email: str) -> bool:
        """
        Send a test email to verify email service configuration.

        Args:
            recipient_email: Test recipient email

        Returns:
            True if successful
        """
        subject = "Test Email from AI Newsletter Platform"
        html_content = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
        </head>
        <body style="font-family: Arial, sans-serif; padding: 20px;">
            <h1 style="color: #3498db;">Test Email</h1>
            <p>This is a test email from the AI Newsletter Platform.</p>
            <p>If you received this, your email configuration is working correctly!</p>
            <p style="color: #7f8c8d; font-size: 12px; margin-top: 30px;">
                Sent at: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC
            </p>
        </body>
        </html>
        """

        success, message_id, error = self.send_newsletter(recipient_email, subject, html_content)
        return success
