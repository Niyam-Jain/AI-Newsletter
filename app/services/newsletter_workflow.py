"""Newsletter generation workflow - orchestrates the complete newsletter process."""
from datetime import datetime
from typing import List, Optional
import json
import logging
from sqlalchemy.orm import Session
from app.models import Topic, Subscription, NewsletterRun, NewsletterItem, EmailLog, User
from app.services.news_ingestion import NewsIngestionService
from app.services.ranking import RankingService
from app.services.llm_service import LLMService
from app.services.email_service import EmailService
from app.core.config import settings
from app.core.utils import get_date_range

logger = logging.getLogger(__name__)


class NewsletterWorkflow:
    """Orchestrates the complete newsletter generation and distribution workflow."""

    def __init__(self, db: Session):
        self.db = db
        self.news_service = NewsIngestionService()
        self.ranking_service = RankingService()
        self.llm_service = LLMService()
        self.email_service = EmailService()

    def generate_and_send_newsletters(self, frequency: str) -> dict:
        """
        Generate and send newsletters for all active topics with the given frequency.

        Args:
            frequency: 'daily' or 'weekly'

        Returns:
            Dictionary with statistics
        """
        logger.info(f"Starting {frequency} newsletter generation workflow")

        stats = {
            "frequency": frequency,
            "topics_processed": 0,
            "newsletters_generated": 0,
            "emails_sent": 0,
            "emails_failed": 0,
            "errors": [],
        }

        # Get all active topics
        topics = self.db.query(Topic).filter(Topic.is_active == True).all()

        for topic in topics:
            try:
                # Check if this topic has any active subscriptions for this frequency
                subscription_count = (
                    self.db.query(Subscription)
                    .filter(
                        Subscription.topic_id == topic.id,
                        Subscription.frequency == frequency,
                        Subscription.is_active == True,
                    )
                    .count()
                )

                if subscription_count == 0:
                    logger.info(f"No {frequency} subscriptions for topic {topic.name}, skipping")
                    continue

                logger.info(f"Processing topic: {topic.name} ({subscription_count} subscribers)")

                # Generate newsletter for this topic
                newsletter_run = self._generate_newsletter_for_topic(topic, frequency)

                if newsletter_run and newsletter_run.status == "completed":
                    stats["newsletters_generated"] += 1

                    # Send to all subscribers
                    sent, failed = self._send_newsletter_to_subscribers(newsletter_run, topic, frequency)
                    stats["emails_sent"] += sent
                    stats["emails_failed"] += failed

                stats["topics_processed"] += 1

            except Exception as e:
                error_msg = f"Error processing topic {topic.name}: {str(e)}"
                logger.error(error_msg)
                stats["errors"].append(error_msg)

        logger.info(f"Newsletter workflow completed: {stats}")
        return stats

    def _generate_newsletter_for_topic(self, topic: Topic, frequency: str) -> Optional[NewsletterRun]:
        """
        Generate a newsletter for a specific topic.

        Args:
            topic: Topic object
            frequency: 'daily' or 'weekly'

        Returns:
            NewsletterRun object or None if failed
        """
        try:
            # Get date range
            start_date, end_date = get_date_range(frequency)

            # Create newsletter run record
            newsletter_run = NewsletterRun(
                topic_id=topic.id,
                frequency=frequency,
                status="processing",
                period_start=start_date,
                period_end=end_date,
            )
            self.db.add(newsletter_run)
            self.db.commit()

            # Parse RSS feeds from JSON
            rss_feeds = []
            if topic.rss_feeds:
                try:
                    rss_feeds = json.loads(topic.rss_feeds)
                except:
                    rss_feeds = []

            # Fetch news articles
            logger.info(f"Fetching news for {topic.name}")
            articles = self.news_service.fetch_news_for_topic(
                topic_name=topic.name,
                rss_feeds=rss_feeds,
                news_api_query=topic.news_api_query,
                start_date=start_date,
                end_date=end_date,
            )

            if not articles:
                logger.warning(f"No articles found for {topic.name}")
                newsletter_run.status = "failed"
                newsletter_run.error_message = "No articles found for this period"
                self.db.commit()
                return newsletter_run

            # Rank and select top articles
            logger.info(f"Ranking articles for {topic.name}")
            ranked_articles = self.ranking_service.select_top_articles(
                articles,
                min_articles=settings.MIN_ARTICLES_PER_NEWSLETTER,
                max_articles=settings.MAX_ARTICLES_PER_NEWSLETTER,
            )

            # Store articles in database
            for idx, (article, score) in enumerate(ranked_articles, 1):
                newsletter_item = NewsletterItem(
                    newsletter_run_id=newsletter_run.id,
                    title=article.title,
                    url=article.url,
                    source=article.source,
                    published_at=article.published_at,
                    description=article.description,
                    content=article.content,
                    rank_score=score,
                    display_order=idx,
                )
                self.db.add(newsletter_item)

            self.db.commit()

            # Generate content with LLM
            logger.info(f"Generating newsletter content with LLM for {topic.name}")
            newsletter_content = self.llm_service.generate_newsletter_content(
                topic_name=topic.name,
                articles=ranked_articles,
                frequency=frequency,
            )

            # Update newsletter items with LLM-generated summaries
            items = (
                self.db.query(NewsletterItem)
                .filter(NewsletterItem.newsletter_run_id == newsletter_run.id)
                .order_by(NewsletterItem.display_order)
                .all()
            )

            for item, summary_data in zip(items, newsletter_content["article_summaries"]):
                item.summary = summary_data.get("summary", "")
                item.why_matters = summary_data.get("why_matters", "")

            # Generate HTML content
            # We'll use a placeholder unsubscribe URL - will be personalized per user when sending
            html_content = self.llm_service.format_newsletter_html(
                topic_name=topic.name,
                subject_line=newsletter_content["subject_line"],
                introduction=newsletter_content["introduction"],
                article_summaries=newsletter_content["article_summaries"],
                unsubscribe_url="{{UNSUBSCRIBE_URL}}",  # Placeholder
            )

            # Update newsletter run
            newsletter_run.subject_line = newsletter_content["subject_line"]
            newsletter_run.introduction = newsletter_content["introduction"]
            newsletter_run.html_content = html_content
            newsletter_run.status = "completed"

            self.db.commit()

            logger.info(f"Newsletter generated successfully for {topic.name}")
            return newsletter_run

        except Exception as e:
            logger.error(f"Error generating newsletter for {topic.name}: {e}")
            if newsletter_run:
                newsletter_run.status = "failed"
                newsletter_run.error_message = str(e)
                self.db.commit()
            return None

    def _send_newsletter_to_subscribers(
        self, newsletter_run: NewsletterRun, topic: Topic, frequency: str
    ) -> tuple[int, int]:
        """
        Send newsletter to all subscribers.

        Args:
            newsletter_run: Newsletter run object
            topic: Topic object
            frequency: Newsletter frequency

        Returns:
            Tuple of (sent_count, failed_count)
        """
        sent_count = 0
        failed_count = 0

        # Get all active subscribers for this topic and frequency
        subscriptions = (
            self.db.query(Subscription)
            .join(User)
            .filter(
                Subscription.topic_id == topic.id,
                Subscription.frequency == frequency,
                Subscription.is_active == True,
                User.is_active == True,
            )
            .all()
        )

        logger.info(f"Sending newsletter to {len(subscriptions)} subscribers")

        for subscription in subscriptions:
            try:
                user = subscription.user

                # Create personalized unsubscribe URL
                unsubscribe_url = f"{settings.BASE_URL}/api/unsubscribe?token={user.unsubscribe_token}&topic={topic.slug}"

                # Replace placeholder with actual unsubscribe URL
                personalized_html = newsletter_run.html_content.replace("{{UNSUBSCRIBE_URL}}", unsubscribe_url)

                # Send email
                success, message_id, error = self.email_service.send_newsletter(
                    recipient_email=user.email,
                    subject=newsletter_run.subject_line,
                    html_content=personalized_html,
                )

                # Create email log
                email_log = EmailLog(
                    user_id=user.id,
                    newsletter_run_id=newsletter_run.id,
                    recipient_email=user.email,
                    subject=newsletter_run.subject_line,
                    status="sent" if success else "failed",
                    provider_message_id=message_id,
                    error_message=error,
                    sent_at=datetime.utcnow() if success else None,
                )
                self.db.add(email_log)

                if success:
                    sent_count += 1
                else:
                    failed_count += 1

            except Exception as e:
                logger.error(f"Error sending newsletter to {subscription.user.email}: {e}")
                failed_count += 1

        self.db.commit()

        logger.info(f"Newsletter delivery complete: {sent_count} sent, {failed_count} failed")
        return sent_count, failed_count

    def generate_newsletter_for_topic_now(self, topic_slug: str, frequency: str = "daily") -> Optional[NewsletterRun]:
        """
        Manually trigger newsletter generation for a specific topic (useful for testing).

        Args:
            topic_slug: Topic slug
            frequency: Newsletter frequency

        Returns:
            NewsletterRun object or None
        """
        topic = self.db.query(Topic).filter(Topic.slug == topic_slug, Topic.is_active == True).first()

        if not topic:
            logger.error(f"Topic not found: {topic_slug}")
            return None

        return self._generate_newsletter_for_topic(topic, frequency)
