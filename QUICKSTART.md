# Quick Start Guide

Get the AI Newsletter Platform up and running in 5 minutes.

## Prerequisites

- Python 3.10+
- API Keys (get these first):
  - OpenAI: https://platform.openai.com/api-keys
  - SendGrid: https://app.sendgrid.com/settings/api_keys
  - News API (optional): https://newsapi.org/register

## Installation Steps

### 1. Setup Virtual Environment

```bash
cd ai-newsletter-platform
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
# Copy template
cp .env.example .env

# Edit .env and add your API keys
# Minimum required:
#   OPENAI_API_KEY=sk-...
#   SENDGRID_API_KEY=SG....
#   DATABASE_URL=sqlite:///./newsletter.db  # For quick start
#   FROM_EMAIL=your-email@example.com
```

### 4. Initialize Database

```bash
python -m app.cli setup
```

This will:
- Create database tables
- Seed 3 default topics (Sports, World News, US Stocks)

### 5. Start the Server

```bash
uvicorn app.main:app --reload
```

The server will start at http://localhost:8000

### 6. Test the API

Open your browser and visit:
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## Testing the System

### Subscribe to a Newsletter

Using the interactive docs at http://localhost:8000/docs:

1. Go to POST `/api/subscribe`
2. Click "Try it out"
3. Enter:
```json
{
  "email": "your-email@example.com",
  "topic_slugs": ["sports"],
  "frequency": "daily"
}
```
4. Click "Execute"

### Generate a Test Newsletter

```bash
# Generate newsletter for sports topic
python -m app.cli generate-newsletter sports

# This will:
# - Fetch latest sports news
# - Rank articles
# - Generate AI summaries
# - Create HTML newsletter
```

### Send Test Email

The generated newsletter won't be automatically sent with the CLI command. To test email delivery:

```bash
# Run the full workflow (generate + send)
python -m app.cli run-newsletters --frequency daily
```

## Understanding the Workflow

1. **User subscribes** → Creates user + subscription in database
2. **Scheduler runs** (daily at 5 AM) → Triggers newsletter generation
3. **News fetching** → Collects articles from RSS + News API
4. **Ranking** → Selects top 5-10 articles
5. **LLM processing** → Generates summaries and format
6. **Email delivery** → Sends to all subscribers

## Next Steps

### Add More Topics

```python
# Create a new topic
from app.core.database import SessionLocal
from app.models import Topic
import json

db = SessionLocal()

topic = Topic(
    name="Technology",
    slug="technology",
    description="Latest tech news",
    rss_feeds=json.dumps([
        "https://techcrunch.com/feed/"
    ]),
    news_api_query="technology",
    is_active=True
)

db.add(topic)
db.commit()
```

### Customize Schedule

Edit `.env`:

```env
# Run daily newsletter at 8:00 AM
DAILY_NEWSLETTER_HOUR=8
DAILY_NEWSLETTER_MINUTE=0

# Run weekly newsletter on Friday at 9:00 AM
WEEKLY_NEWSLETTER_DAY=4  # 0=Monday, 4=Friday
WEEKLY_NEWSLETTER_HOUR=9
```

### View Logs

The application logs to stdout. You'll see:
- Scheduled job runs
- Newsletter generation progress
- Email delivery status
- Any errors

### Check Database

```bash
# List topics
python -m app.cli list-topics

# For SQLite, use:
sqlite3 newsletter.db "SELECT * FROM users;"
sqlite3 newsletter.db "SELECT * FROM subscriptions;"
```

## Common Commands

```bash
# List available topics
python -m app.cli list-topics

# Generate newsletter for specific topic
python -m app.cli generate-newsletter <topic-slug>

# Run all daily newsletters
python -m app.cli run-newsletters --frequency daily

# Run all weekly newsletters
python -m app.cli run-newsletters --frequency weekly

# View API documentation
# Visit: http://localhost:8000/docs
```

## Troubleshooting

### "No articles found"
- Check RSS feeds are accessible
- Verify News API key is valid
- Try a different date range (weekly vs daily)

### "Email not sending"
- Verify SendGrid API key
- Check FROM_EMAIL is verified in SendGrid
- Review SendGrid dashboard for errors

### "OpenAI API error"
- Check API key is valid
- Verify you have credits
- Check rate limits

### "Database errors"
- Ensure database exists (for PostgreSQL)
- Check DATABASE_URL is correct
- Run `python -m app.cli init-database`

## Production Checklist

Before deploying to production:

- [ ] Use PostgreSQL instead of SQLite
- [ ] Set `DEBUG=False`
- [ ] Use strong database credentials
- [ ] Secure API keys (environment variables or secret manager)
- [ ] Set up proper logging and monitoring
- [ ] Configure CORS for your domain
- [ ] Update `BASE_URL` to production domain
- [ ] Set up SSL/TLS for API
- [ ] Configure email domain in SendGrid
- [ ] Test unsubscribe links work
- [ ] Set up backup schedule for database
- [ ] Monitor OpenAI API usage and costs

## Need Help?

Refer to the full [README.md](README.md) for detailed documentation.
