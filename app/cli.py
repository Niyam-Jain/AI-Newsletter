"""CLI commands for managing the newsletter platform."""
import click
import json
from app.core.database import SessionLocal, init_db
from app.models import Topic
from app.services.newsletter_workflow import NewsletterWorkflow
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@click.group()
def cli():
    """Newsletter Platform CLI."""
    pass


@cli.command()
def init_database():
    """Initialize the database and create tables."""
    click.echo("Initializing database...")
    init_db()
    click.echo("✓ Database initialized successfully")


@cli.command()
def seed_topics():
    """Seed the database with default topics."""
    db = SessionLocal()
    try:
        click.echo("Seeding topics...")

        topics_data = [
            {
                "name": "Sports",
                "slug": "sports",
                "description": "Latest sports news, scores, and updates from around the world",
                "rss_feeds": json.dumps([
                    "http://feeds.bbci.co.uk/sport/rss.xml",
                    "https://www.espn.com/espn/rss/news",
                ]),
                "news_api_query": "sports OR football OR basketball OR baseball OR soccer",
            },
            {
                "name": "World News",
                "slug": "world-news",
                "description": "Breaking news and current events from around the globe",
                "rss_feeds": json.dumps([
                    "http://feeds.bbci.co.uk/news/world/rss.xml",
                    "https://feeds.reuters.com/reuters/worldNews",
                    "https://rss.nytimes.com/services/xml/rss/nyt/World.xml",
                ]),
                "news_api_query": "world news OR international OR global events",
            },
            {
                "name": "US Stocks",
                "slug": "us-stocks",
                "description": "Stock market updates, financial news, and economic analysis",
                "rss_feeds": json.dumps([
                    "https://feeds.bloomberg.com/markets/news.rss",
                    "https://www.cnbc.com/id/100003114/device/rss/rss.html",
                ]),
                "news_api_query": "stock market OR NYSE OR NASDAQ OR S&P 500 OR Dow Jones OR Wall Street",
            },
        ]

        for topic_data in topics_data:
            # Check if topic already exists
            existing = db.query(Topic).filter(Topic.slug == topic_data["slug"]).first()
            if existing:
                click.echo(f"  • Topic '{topic_data['name']}' already exists, skipping")
                continue

            topic = Topic(**topic_data)
            db.add(topic)
            click.echo(f"  • Created topic: {topic_data['name']}")

        db.commit()
        click.echo("✓ Topics seeded successfully")

    except Exception as e:
        click.echo(f"✗ Error seeding topics: {e}")
        db.rollback()
    finally:
        db.close()


@cli.command()
@click.argument("topic_slug")
@click.option("--frequency", "-f", default="daily", help="Newsletter frequency (daily/weekly)")
def generate_newsletter(topic_slug, frequency):
    """Generate a newsletter for a specific topic (for testing)."""
    db = SessionLocal()
    try:
        click.echo(f"Generating {frequency} newsletter for topic: {topic_slug}")

        workflow = NewsletterWorkflow(db)
        newsletter_run = workflow.generate_newsletter_for_topic_now(topic_slug, frequency)

        if newsletter_run:
            if newsletter_run.status == "completed":
                click.echo(f"✓ Newsletter generated successfully (ID: {newsletter_run.id})")
                click.echo(f"  Subject: {newsletter_run.subject_line}")
                click.echo(f"  Articles: {len(newsletter_run.items)}")
            else:
                click.echo(f"✗ Newsletter generation failed: {newsletter_run.error_message}")
        else:
            click.echo("✗ Failed to generate newsletter")

    except Exception as e:
        click.echo(f"✗ Error: {e}")
    finally:
        db.close()


@cli.command()
@click.option("--frequency", "-f", default="daily", help="Newsletter frequency (daily/weekly)")
def run_newsletters(frequency):
    """Run newsletter generation and delivery for all topics."""
    db = SessionLocal()
    try:
        click.echo(f"Running {frequency} newsletters for all topics...")

        workflow = NewsletterWorkflow(db)
        stats = workflow.generate_and_send_newsletters(frequency)

        click.echo("\n✓ Newsletter run completed:")
        click.echo(f"  Topics processed: {stats['topics_processed']}")
        click.echo(f"  Newsletters generated: {stats['newsletters_generated']}")
        click.echo(f"  Emails sent: {stats['emails_sent']}")
        click.echo(f"  Emails failed: {stats['emails_failed']}")

        if stats['errors']:
            click.echo(f"\n  Errors:")
            for error in stats['errors']:
                click.echo(f"    • {error}")

    except Exception as e:
        click.echo(f"✗ Error: {e}")
    finally:
        db.close()


@cli.command()
def list_topics():
    """List all topics in the database."""
    db = SessionLocal()
    try:
        topics = db.query(Topic).all()

        if not topics:
            click.echo("No topics found. Run 'seed_topics' to add default topics.")
            return

        click.echo("\nAvailable Topics:")
        click.echo("-" * 60)
        for topic in topics:
            status = "Active" if topic.is_active else "Inactive"
            click.echo(f"\n{topic.name} ({topic.slug}) - {status}")
            click.echo(f"  {topic.description}")

            # Count subscriptions
            from app.models import Subscription
            sub_count = db.query(Subscription).filter(Subscription.topic_id == topic.id, Subscription.is_active == True).count()
            click.echo(f"  Subscribers: {sub_count}")

    finally:
        db.close()


@cli.command()
def setup():
    """Complete setup: initialize database and seed topics."""
    click.echo("=" * 60)
    click.echo("AI Newsletter Platform - Setup")
    click.echo("=" * 60)
    click.echo()

    # Initialize database
    init_database.callback()
    click.echo()

    # Seed topics
    seed_topics.callback()
    click.echo()

    click.echo("=" * 60)
    click.echo("✓ Setup completed successfully!")
    click.echo("=" * 60)
    click.echo("\nNext steps:")
    click.echo("1. Configure your .env file with API keys")
    click.echo("2. Run the server: uvicorn app.main:app --reload")
    click.echo("3. Visit http://localhost:8000/docs for API documentation")


if __name__ == "__main__":
    cli()
