# Quick Reference Guide

Your AI Newsletter Platform is running at: **http://localhost:8000**

## 🌐 Web Interfaces

### 🏠 Landing Page (NEW!)
**URL:** http://localhost:8000

**The main subscription page where users can:**
- View all available newsletters with beautiful cards
- Subscribe by entering their name and email
- Select multiple newsletters to subscribe to
- Choose between daily or weekly delivery
- Get instant confirmation of subscription

**This is the page your users will see!** It's a fully functional, beautiful landing page that handles all subscriptions.

### Interactive API Documentation
**URL:** http://localhost:8000/docs

This is for developers to test all endpoints! You can:
- Try out all API calls
- See request/response examples
- Test subscriptions interactively

### Alternative Docs
**URL:** http://localhost:8000/redoc

---

## 🔥 Quick Commands

### View Sample Newsletter
```bash
cd ai-newsletter-platform
start sample_newsletter.html
```

### Generate Newsletters for All Topics

**Sports Newsletter:**
```bash
cd ai-newsletter-platform
./venv/Scripts/python.exe -m app.cli generate-newsletter sports
```

**World News Newsletter:**
```bash
./venv/Scripts/python.exe -m app.cli generate-newsletter world-news
```

**US Stocks Newsletter:**
```bash
./venv/Scripts/python.exe -m app.cli generate-newsletter us-stocks
```

---

## 📡 API Endpoints (curl examples)

### 1. List All Topics
```bash
curl http://localhost:8000/api/topics
```

### 2. Subscribe to Newsletter
```bash
curl -X POST http://localhost:8000/api/subscribe \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"your-email@example.com\",\"topic_slugs\":[\"sports\"],\"frequency\":\"daily\"}"
```

**Frequency options:** `daily` or `weekly`

**Available topics:**
- `sports`
- `world-news`
- `us-stocks`

### 3. View User Subscriptions
```bash
curl http://localhost:8000/api/subscriptions/your-email@example.com
```

### 4. Check System Health
```bash
curl http://localhost:8000/api/health
```

---

## 🎯 Testing in Browser

### Test Subscribe (Swagger UI)
1. Open http://localhost:8000/docs
2. Find `POST /api/subscribe`
3. Click "Try it out"
4. Enter:
```json
{
  "email": "test@example.com",
  "topic_slugs": ["sports", "world-news"],
  "frequency": "daily"
}
```
5. Click "Execute"

---

## 🗂️ Database Queries

### View All Newsletter Runs
```bash
cd ai-newsletter-platform
./venv/Scripts/python.exe -c "from app.core.database import SessionLocal; from app.models import NewsletterRun; db=SessionLocal(); runs=db.query(NewsletterRun).all(); [print(f'{r.id}. {r.topic.name} - {r.status}') for r in runs]; db.close()"
```

### View Latest Newsletter
```bash
./venv/Scripts/python.exe -c "from app.core.database import SessionLocal; from app.models import NewsletterRun; db=SessionLocal(); run=db.query(NewsletterRun).order_by(NewsletterRun.id.desc()).first(); print(f'Subject: {run.subject_line}'); print(f'Status: {run.status}'); print(f'Articles: {len(run.items)}'); db.close()"
```

### View All Subscribers
```bash
./venv/Scripts/python.exe -c "from app.core.database import SessionLocal; from app.models import User; db=SessionLocal(); users=db.query(User).all(); [print(f'{u.email} - {len(u.subscriptions)} subscriptions') for u in users]; db.close()"
```

---

## ⏰ Scheduler Info

The scheduler is currently running and will automatically generate newsletters:

**Daily Newsletters:** Every day at 1:00 PM
**Weekly Newsletters:** Every Monday at 1:00 PM

To change the schedule, edit `.env`:
```env
DAILY_NEWSLETTER_HOUR=8    # 8 AM instead of 1 PM
WEEKLY_NEWSLETTER_DAY=4     # Friday instead of Monday (0=Mon, 4=Fri)
```

---

## 🎨 What's Working

✅ **News Collection**
- RSS Feeds: BBC Sport, ESPN, Bloomberg, CNBC, Reuters, NYT
- News API: Additional 100 articles per topic

✅ **AI Summarization**
- Using Google Gemini 1.5 Flash
- Generating subject lines, introductions, summaries
- "Why it matters" sections for each article

✅ **API Endpoints**
- Subscribe/Unsubscribe
- List topics
- View subscriptions
- Health checks

✅ **Newsletter Generation**
- 10 top articles per topic
- Beautiful HTML emails
- Personalized unsubscribe links

---

## 📊 Current Status

### Active Subscriptions
- demo@example.com → Sports (daily), World News (daily)
- test@example.com → Sports (daily), World News (daily)

### Generated Newsletters
- Sports Newsletter (completed)

### Server Status
- Running on: http://localhost:8000
- Database: SQLite (newsletter.db)
- Scheduler: Active

---

## 🛠️ Common Tasks

### Stop the Server
Press `Ctrl+C` in the terminal where the server is running

Or programmatically:
```bash
# Find the task ID
/tasks

# Stop it
# Use TaskStop tool
```

### Restart the Server
```bash
cd ai-newsletter-platform
./venv/Scripts/python.exe -m uvicorn app.main:app --reload
```

### View Server Logs
Check the terminal where the server is running for real-time logs

---

## 💡 Tips

1. **Use the Swagger UI** at /docs for the best testing experience
2. **Sample newsletter** is saved as `sample_newsletter.html` - open it to see the result
3. **Test different topics** - each has unique news sources
4. **Try weekly frequency** - generates summaries for the past 7 days
5. **Check the database** - All data is stored in `newsletter.db`

---

## 🚀 Next Steps

1. **Add SendGrid API key** to actually send emails
2. **Deploy to production** (see DEPLOYMENT.md)
3. **Add more topics** (use CLI: `python -m app.cli seed-topics`)
4. **Customize email templates** (edit `app/services/llm_service.py`)

---

**Need Help?**
- Full docs: README.md
- Quick setup: QUICKSTART.md
- Database info: DATABASE_SCHEMA.md
- Production deploy: DEPLOYMENT.md
