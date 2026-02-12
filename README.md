# AI-Powered Newsletter Platform

A production-ready, AI-powered newsletter system that automatically curates, summarizes, and delivers topic-based newsletters to subscribers.

## Features

- **Subscription Management**: Users can subscribe to multiple topics with customizable delivery frequency (daily/weekly)
- **Automated News Collection**: Fetches news from RSS feeds and News API
- **AI-Powered Curation**: Uses LLM (OpenAI GPT) to rank, summarize, and format content
- **Smart Ranking**: Hybrid ranking system combining heuristics and content quality metrics
- **Email Delivery**: Professional HTML emails sent via SendGrid
- **Scheduled Delivery**: Automated daily and weekly newsletter generation
- **Unsubscribe Support**: One-click unsubscribe links for each topic
- **RESTful API**: Complete API for subscription management

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                  Newsletter Platform                         │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────┐      ┌─────────────────┐                 │
│  │   FastAPI    │◄────►│   PostgreSQL    │                 │
│  │   Backend    │      │    Database     │                 │
│  └──────┬───────┘      └─────────────────┘                 │
│         │                                                    │
│         ├──► News Ingestion ──► RSS Feeds + News API       │
│         ├──► Ranking Service ──► Heuristics + LLM          │
│         ├──► LLM Service ──────► OpenAI API                │
│         ├──► Email Service ────► SendGrid                   │
│         └──► APScheduler ──────► Daily/Weekly Jobs          │
└─────────────────────────────────────────────────────────────┘
```

## Project Structure

```
ai-newsletter-platform/
├── app/
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py              # API endpoints
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py              # Configuration settings
│   │   ├── database.py            # Database setup
│   │   ├── scheduler.py           # Job scheduler
│   │   └── utils.py               # Utility functions
│   ├── models/
│   │   ├── __init__.py
│   │   ├── base.py                # Base model
│   │   ├── user.py                # User model
│   │   ├── topic.py               # Topic model
│   │   ├── subscription.py        # Subscription model
│   │   ├── newsletter.py          # Newsletter models
│   │   └── email_log.py           # Email log model
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── user.py                # User schemas
│   │   ├── topic.py               # Topic schemas
│   │   └── subscription.py        # Subscription schemas
│   ├── services/
│   │   ├── __init__.py
│   │   ├── news_ingestion.py     # News fetching service
│   │   ├── ranking.py             # Article ranking service
│   │   ├── llm_service.py         # LLM summarization service
│   │   ├── email_service.py       # Email delivery service
│   │   └── newsletter_workflow.py # Newsletter orchestration
│   ├── __init__.py
│   ├── cli.py                     # CLI commands
│   └── main.py                    # FastAPI application
├── tests/                         # Test files
├── .env.example                   # Environment template
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation & Setup

### Prerequisites

- Python 3.10+
- PostgreSQL (or SQLite for development)
- OpenAI API key
- SendGrid API key
- News API key (optional but recommended)

### Step 1: Clone and Setup

```bash
# Navigate to the project directory
cd ai-newsletter-platform

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your API keys
# Required:
#   - OPENAI_API_KEY
#   - SENDGRID_API_KEY
#   - DATABASE_URL
# Optional:
#   - NEWS_API_KEY
```

### Step 3: Database Setup

**Option A: PostgreSQL (Recommended for Production)**

```bash
# Install PostgreSQL and create database
createdb newsletter_db

# Create user and grant permissions
psql -d newsletter_db -c "CREATE USER newsletter WITH PASSWORD 'newsletter';"
psql -d newsletter_db -c "GRANT ALL PRIVILEGES ON DATABASE newsletter_db TO newsletter;"

# Update DATABASE_URL in .env:
# DATABASE_URL=postgresql://newsletter:newsletter@localhost:5432/newsletter_db
```

**Option B: SQLite (Development/Testing)**

```bash
# Update DATABASE_URL in .env:
# DATABASE_URL=sqlite:///./newsletter.db
```

### Step 4: Initialize Database

```bash
# Run the setup command (initializes DB and seeds topics)
python -m app.cli setup

# Or run commands individually:
python -m app.cli init-database
python -m app.cli seed-topics
```

### Step 5: Get API Keys

1. **OpenAI API Key**: https://platform.openai.com/api-keys
2. **SendGrid API Key**: https://app.sendgrid.com/settings/api_keys
3. **News API Key** (optional): https://newsapi.org/register

## Running the Application

### Start the Server

```bash
# Development mode with auto-reload
uvicorn app.main:app --reload

# Production mode
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

The API will be available at:
- API: http://localhost:8000
- Interactive docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Using the API

#### 1. List Available Topics

```bash
curl http://localhost:8000/api/topics
```

#### 2. Subscribe to Topics

```bash
curl -X POST http://localhost:8000/api/subscribe \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "topic_slugs": ["sports", "world-news"],
    "frequency": "daily"
  }'
```

#### 3. View User Subscriptions

```bash
curl http://localhost:8000/api/subscriptions/user@example.com
```

#### 4. Unsubscribe (via URL from email)

```bash
curl "http://localhost:8000/api/unsubscribe?token=USER_TOKEN&topic=sports"
```

## CLI Commands

The platform includes a CLI for management tasks:

```bash
# Complete setup (init DB + seed topics)
python -m app.cli setup

# Initialize database
python -m app.cli init-database

# Seed default topics
python -m app.cli seed-topics

# List all topics
python -m app.cli list-topics

# Generate newsletter for specific topic (testing)
python -m app.cli generate-newsletter sports
python -m app.cli generate-newsletter world-news --frequency weekly

# Run newsletters for all topics
python -m app.cli run-newsletters --frequency daily
python -m app.cli run-newsletters --frequency weekly
```

## Default Topics

The system comes with three pre-configured topics:

1. **Sports** - Latest sports news and updates
2. **World News** - Breaking news and global events
3. **US Stocks** - Stock market and financial news

### Adding Custom Topics

You can add topics directly in the database or via the CLI:

```python
# Example: Add via Python
from app.core.database import SessionLocal
from app.models import Topic
import json

db = SessionLocal()

topic = Topic(
    name="Technology",
    slug="technology",
    description="Latest tech news and innovations",
    rss_feeds=json.dumps([
        "https://techcrunch.com/feed/",
        "https://www.theverge.com/rss/index.xml"
    ]),
    news_api_query="technology OR AI OR software OR hardware",
    is_active=True
)

db.add(topic)
db.commit()
db.close()
```

## Scheduling

Newsletters are automatically generated and sent based on the schedule configured in `.env`:

- **Daily newsletters**: Run every day at 5:00 AM (configurable)
- **Weekly newsletters**: Run every Monday at 5:00 AM (configurable)

### Configuration Options

```env
# Daily newsletter time
DAILY_NEWSLETTER_HOUR=5
DAILY_NEWSLETTER_MINUTE=0

# Weekly newsletter (0=Monday, 6=Sunday)
WEEKLY_NEWSLETTER_DAY=0
WEEKLY_NEWSLETTER_HOUR=5
WEEKLY_NEWSLETTER_MINUTE=0
```

### Manual Newsletter Generation

For testing or manual triggers:

```bash
# Generate newsletter for a specific topic
python -m app.cli generate-newsletter sports --frequency daily

# Run all newsletters immediately
python -m app.cli run-newsletters --frequency daily
```

## Database Schema

### Users
- `id`: Primary key
- `email`: User email (unique)
- `unsubscribe_token`: Secure token for unsubscribe links
- `is_active`: Account status
- `created_at`, `updated_at`: Timestamps

### Topics
- `id`: Primary key
- `name`: Topic name
- `slug`: URL-friendly identifier
- `description`: Topic description
- `rss_feeds`: JSON array of RSS feed URLs
- `news_api_query`: News API search query
- `is_active`: Topic status

### Subscriptions
- `id`: Primary key
- `user_id`: Foreign key to users
- `topic_id`: Foreign key to topics
- `frequency`: 'daily' or 'weekly'
- `is_active`: Subscription status

### NewsletterRuns
- `id`: Primary key
- `topic_id`: Foreign key to topics
- `frequency`: Newsletter frequency
- `status`: 'pending', 'processing', 'completed', 'failed'
- `period_start`, `period_end`: Date range covered
- `subject_line`, `introduction`, `html_content`: Generated content

### NewsletterItems
- `id`: Primary key
- `newsletter_run_id`: Foreign key to newsletter_runs
- `title`, `url`, `source`: Article details
- `rank_score`: Ranking score
- `summary`, `why_matters`: LLM-generated content

### EmailLogs
- `id`: Primary key
- `user_id`, `newsletter_run_id`: Foreign keys
- `status`: 'pending', 'sent', 'failed'
- `provider_message_id`: SendGrid message ID
- `error_message`: Error details if failed

## Configuration

All configuration is managed through environment variables in `.env`:

### Core Settings
- `APP_NAME`: Application name
- `DEBUG`: Debug mode (True/False)
- `DATABASE_URL`: Database connection string

### API Keys
- `OPENAI_API_KEY`: OpenAI API key
- `NEWS_API_KEY`: News API key
- `SENDGRID_API_KEY`: SendGrid API key

### Email Settings
- `FROM_EMAIL`: Sender email address
- `FROM_NAME`: Sender name

### Newsletter Settings
- `MAX_ARTICLES_PER_NEWSLETTER`: Maximum articles per newsletter (default: 10)
- `MIN_ARTICLES_PER_NEWSLETTER`: Minimum articles per newsletter (default: 5)

### LLM Settings
- `LLM_MODEL`: OpenAI model (e.g., 'gpt-4o-mini', 'gpt-4o')
- `LLM_TEMPERATURE`: Temperature for generation (0.0-1.0)
- `LLM_MAX_TOKENS`: Maximum tokens per request

## Production Deployment

### Using Docker (Recommended)

Create a `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Environment Variables

Ensure all required environment variables are set in production:
- Use strong, unique passwords for database
- Keep API keys secure (use secret management)
- Set `DEBUG=False`
- Update `BASE_URL` to your production domain

### Process Management

Use a process manager like Supervisor or systemd:

```bash
# Example systemd service
[Unit]
Description=Newsletter Platform
After=network.target

[Service]
User=www-data
WorkingDirectory=/var/www/newsletter-platform
Environment="PATH=/var/www/newsletter-platform/venv/bin"
ExecStart=/var/www/newsletter-platform/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000

[Install]
WantedBy=multi-user.target
```

## Monitoring & Logging

Logs are written to stdout. In production, configure proper log aggregation:

```python
# app/main.py includes basic logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
```

## Testing

```bash
# Run tests (if test suite is implemented)
pytest tests/

# Test specific newsletter generation
python -m app.cli generate-newsletter sports
```

## Troubleshooting

### Common Issues

1. **Database connection errors**: Verify DATABASE_URL and database is running
2. **API key errors**: Check all API keys are correctly set in .env
3. **No articles found**: Verify RSS feeds are accessible and News API quota
4. **Email not sending**: Check SendGrid API key and sender email verification
5. **Scheduler not running**: Ensure app is running continuously (not just during API requests)

### Debug Mode

Enable debug mode in `.env`:
```env
DEBUG=True
```

This will:
- Show detailed error messages
- Log SQL queries
- Enable auto-reload

## Contributing

This is a production-ready system. To extend:

1. Add new topics via CLI or database
2. Add custom RSS feeds to existing topics
3. Modify ranking algorithm in [ranking.py](app/services/ranking.py)
4. Customize email template in [llm_service.py](app/services/llm_service.py)
5. Add new API endpoints in [routes.py](app/api/routes.py)

## License

MIT License - Feel free to use for commercial or personal projects.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review logs for error details
3. Verify all environment variables are correctly set
4. Test with CLI commands before using API

---

Built with FastAPI, SQLAlchemy, OpenAI, and SendGrid.
