"""Scheduler for automated newsletter generation and delivery."""
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import logging
from datetime import datetime, timedelta
from app.core.database import SessionLocal
from app.services.newsletter_workflow import NewsletterWorkflow
from app.core.config import settings
from app.models import NewsletterRun, Topic, Subscription

logger = logging.getLogger(__name__)


class NewsletterScheduler:
    """Scheduler for automated newsletter jobs."""

    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self._setup_jobs()

    def _setup_jobs(self):
        """Setup scheduled jobs."""
        # Daily newsletter job - runs every day at configured hour
        self.scheduler.add_job(
            func=self._run_daily_newsletters,
            trigger=CronTrigger(
                hour=settings.DAILY_NEWSLETTER_HOUR,
                minute=settings.DAILY_NEWSLETTER_MINUTE,
            ),
            id="daily_newsletter_job",
            name="Daily Newsletter Generation",
            replace_existing=True,
        )

        # Weekly newsletter job - runs on configured day at configured hour
        self.scheduler.add_job(
            func=self._run_weekly_newsletters,
            trigger=CronTrigger(
                day_of_week=settings.WEEKLY_NEWSLETTER_DAY,  # 0=Monday, 6=Sunday
                hour=settings.WEEKLY_NEWSLETTER_HOUR,
                minute=settings.WEEKLY_NEWSLETTER_MINUTE,
            ),
            id="weekly_newsletter_job",
            name="Weekly Newsletter Generation",
            replace_existing=True,
        )

        logger.info("Scheduled jobs configured:")
        logger.info(f"  - Daily newsletters: Every day at {settings.DAILY_NEWSLETTER_HOUR:02d}:{settings.DAILY_NEWSLETTER_MINUTE:02d}")
        logger.info(f"  - Weekly newsletters: Day {settings.WEEKLY_NEWSLETTER_DAY} at {settings.WEEKLY_NEWSLETTER_HOUR:02d}:{settings.WEEKLY_NEWSLETTER_MINUTE:02d}")

    def _run_daily_newsletters(self):
        """Job function to generate and send daily newsletters."""
        logger.info("Starting daily newsletter job")
        db = SessionLocal()
        try:
            workflow = NewsletterWorkflow(db)
            stats = workflow.generate_and_send_newsletters(frequency="daily")
            logger.info(f"Daily newsletter job completed: {stats}")
        except Exception as e:
            logger.error(f"Error in daily newsletter job: {e}")
        finally:
            db.close()

    def _run_weekly_newsletters(self):
        """Job function to generate and send weekly newsletters."""
        logger.info("Starting weekly newsletter job")
        db = SessionLocal()
        try:
            workflow = NewsletterWorkflow(db)
            stats = workflow.generate_and_send_newsletters(frequency="weekly")
            logger.info(f"Weekly newsletter job completed: {stats}")
        except Exception as e:
            logger.error(f"Error in weekly newsletter job: {e}")
        finally:
            db.close()

    def check_and_send_missed_newsletters(self):
        """
        Check for missed newsletter sends and send them immediately.
        This is called on startup to catch up on newsletters that should have been sent while the server was down.
        """
        logger.info("Checking for missed newsletter sends...")
        db = SessionLocal()
        try:
            now = datetime.now()
            workflow = NewsletterWorkflow(db)

            # Get all active subscriptions grouped by frequency
            daily_subs = db.query(Subscription).filter(
                Subscription.frequency == "daily",
                Subscription.is_active == True
            ).all()

            weekly_subs = db.query(Subscription).filter(
                Subscription.frequency == "weekly",
                Subscription.is_active == True
            ).all()

            # Check daily newsletters
            if daily_subs:
                # Get the last successful daily newsletter run
                last_daily_run = (
                    db.query(NewsletterRun)
                    .join(Topic)
                    .join(Subscription)
                    .filter(
                        Subscription.frequency == "daily",
                        NewsletterRun.status == "completed"
                    )
                    .order_by(NewsletterRun.created_at.desc())
                    .first()
                )

                if last_daily_run:
                    last_send_time = last_daily_run.created_at
                    # Calculate when the next send should have been (today at scheduled hour)
                    scheduled_today = now.replace(
                        hour=settings.DAILY_NEWSLETTER_HOUR,
                        minute=settings.DAILY_NEWSLETTER_MINUTE,
                        second=0,
                        microsecond=0
                    )

                    # If we're past today's scheduled time and haven't sent today
                    if now > scheduled_today and last_send_time < scheduled_today:
                        logger.info("⚠️ Missed daily newsletter send detected! Sending now...")
                        stats = workflow.generate_and_send_newsletters(frequency="daily")
                        logger.info(f"✅ Caught up on daily newsletters: {stats}")
                    else:
                        logger.info("✓ Daily newsletters are up to date")
                else:
                    # No previous run, send first newsletter
                    logger.info("📧 No previous daily newsletter found. Sending first newsletter...")
                    stats = workflow.generate_and_send_newsletters(frequency="daily")
                    logger.info(f"✅ Sent first daily newsletters: {stats}")

            # Check weekly newsletters
            if weekly_subs:
                last_weekly_run = (
                    db.query(NewsletterRun)
                    .join(Topic)
                    .join(Subscription)
                    .filter(
                        Subscription.frequency == "weekly",
                        NewsletterRun.status == "completed"
                    )
                    .order_by(NewsletterRun.created_at.desc())
                    .first()
                )

                if last_weekly_run:
                    last_send_time = last_weekly_run.created_at
                    # Calculate when the next send should have been (this week's scheduled day)
                    days_since_monday = now.weekday()  # 0=Monday, 6=Sunday
                    scheduled_day_offset = settings.WEEKLY_NEWSLETTER_DAY - days_since_monday

                    if scheduled_day_offset < 0:
                        scheduled_day_offset += 7

                    scheduled_this_week = (now - timedelta(days=days_since_monday - settings.WEEKLY_NEWSLETTER_DAY)).replace(
                        hour=settings.WEEKLY_NEWSLETTER_HOUR,
                        minute=settings.WEEKLY_NEWSLETTER_MINUTE,
                        second=0,
                        microsecond=0
                    )

                    # If we're past this week's scheduled time and haven't sent this week
                    if now > scheduled_this_week and last_send_time < scheduled_this_week:
                        logger.info("⚠️ Missed weekly newsletter send detected! Sending now...")
                        stats = workflow.generate_and_send_newsletters(frequency="weekly")
                        logger.info(f"✅ Caught up on weekly newsletters: {stats}")
                    else:
                        logger.info("✓ Weekly newsletters are up to date")
                else:
                    # No previous run
                    logger.info("📧 No previous weekly newsletter found. Sending first newsletter...")
                    stats = workflow.generate_and_send_newsletters(frequency="weekly")
                    logger.info(f"✅ Sent first weekly newsletters: {stats}")

        except Exception as e:
            logger.error(f"Error checking for missed newsletters: {e}")
        finally:
            db.close()

    def start(self):
        """Start the scheduler and check for missed sends."""
        if not self.scheduler.running:
            # Check for missed newsletters before starting the scheduler
            self.check_and_send_missed_newsletters()

            # Start the scheduler for future sends
            self.scheduler.start()
            logger.info("Newsletter scheduler started")

    def shutdown(self):
        """Shutdown the scheduler."""
        if self.scheduler.running:
            self.scheduler.shutdown()
            logger.info("Newsletter scheduler stopped")

    def get_jobs(self):
        """Get list of scheduled jobs."""
        return self.scheduler.get_jobs()

    def run_job_now(self, job_id: str):
        """
        Manually trigger a job to run immediately.

        Args:
            job_id: ID of the job to run
        """
        job = self.scheduler.get_job(job_id)
        if job:
            job.func()
            logger.info(f"Manually triggered job: {job_id}")
        else:
            logger.error(f"Job not found: {job_id}")


# Global scheduler instance
scheduler = NewsletterScheduler()
