# Production Deployment Guide

Complete guide for deploying the AI Newsletter Platform to production.

## Pre-Deployment Checklist

- [ ] API keys obtained and secured
- [ ] Domain name configured
- [ ] SSL certificate ready
- [ ] Database backup strategy planned
- [ ] Monitoring tools selected
- [ ] Email domain verified in SendGrid
- [ ] Cost estimation completed (OpenAI, SendGrid, hosting)

## Deployment Options

### Option 1: Docker Deployment (Recommended)

#### Prerequisites
- Docker and Docker Compose installed
- Server with 2GB+ RAM
- Port 8000 available

#### Steps

1. **Clone repository on server**
```bash
git clone <repository-url>
cd ai-newsletter-platform
```

2. **Create production .env file**
```bash
cp .env.example .env
nano .env  # Edit with production values
```

Required environment variables:
```env
DATABASE_URL=postgresql://newsletter:STRONG_PASSWORD@postgres:5432/newsletter_db
OPENAI_API_KEY=sk-...
SENDGRID_API_KEY=SG....
NEWS_API_KEY=...
FROM_EMAIL=newsletter@yourdomain.com
FROM_NAME=Your Newsletter Name
BASE_URL=https://yourdomain.com
DEBUG=False
```

3. **Build and start containers**
```bash
docker-compose build
docker-compose up -d
```

4. **Verify deployment**
```bash
# Check containers are running
docker-compose ps

# View logs
docker-compose logs -f app

# Test API
curl http://localhost:8000/api/health
```

5. **Setup reverse proxy (Nginx)**

Create nginx configuration:
```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

6. **Setup SSL with Let's Encrypt**
```bash
sudo certbot --nginx -d yourdomain.com
```

### Option 2: VPS Deployment (DigitalOcean, AWS EC2, etc.)

#### Server Requirements
- Ubuntu 22.04 LTS
- 2GB RAM minimum
- 20GB disk space
- Python 3.10+
- PostgreSQL 14+

#### Installation Steps

1. **Update system**
```bash
sudo apt update && sudo apt upgrade -y
```

2. **Install dependencies**
```bash
sudo apt install -y python3-pip python3-venv postgresql postgresql-contrib nginx
```

3. **Setup PostgreSQL**
```bash
sudo -u postgres psql

CREATE DATABASE newsletter_db;
CREATE USER newsletter WITH PASSWORD 'STRONG_PASSWORD';
GRANT ALL PRIVILEGES ON DATABASE newsletter_db TO newsletter;
\q
```

4. **Clone and setup application**
```bash
cd /var/www
sudo git clone <repository-url> newsletter-platform
cd newsletter-platform
sudo chown -R $USER:$USER .

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

5. **Configure environment**
```bash
cp .env.example .env
nano .env  # Add production values
```

6. **Initialize database**
```bash
python -m app.cli setup
```

7. **Setup systemd service**

Create `/etc/systemd/system/newsletter.service`:
```ini
[Unit]
Description=AI Newsletter Platform
After=network.target postgresql.service

[Service]
Type=simple
User=www-data
WorkingDirectory=/var/www/newsletter-platform
Environment="PATH=/var/www/newsletter-platform/venv/bin"
ExecStart=/var/www/newsletter-platform/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable newsletter
sudo systemctl start newsletter
sudo systemctl status newsletter
```

8. **Setup Nginx reverse proxy**
```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

9. **Setup SSL**
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com
```

### Option 3: Platform-as-a-Service (Heroku, Railway, Render)

#### Heroku Deployment

1. **Install Heroku CLI**
```bash
curl https://cli-assets.heroku.com/install.sh | sh
```

2. **Create Heroku app**
```bash
heroku create your-newsletter-app
```

3. **Add PostgreSQL**
```bash
heroku addons:create heroku-postgresql:mini
```

4. **Set environment variables**
```bash
heroku config:set OPENAI_API_KEY=sk-...
heroku config:set SENDGRID_API_KEY=SG....
heroku config:set NEWS_API_KEY=...
heroku config:set FROM_EMAIL=newsletter@yourdomain.com
heroku config:set BASE_URL=https://your-newsletter-app.herokuapp.com
```

5. **Create Procfile**
```
web: uvicorn app.main:app --host 0.0.0.0 --port $PORT
release: python -m app.cli setup
```

6. **Deploy**
```bash
git push heroku main
```

## Post-Deployment Steps

### 1. Verify Scheduled Jobs

Check that newsletters are being generated:
```bash
# View scheduler logs
docker-compose logs -f app | grep scheduler

# Or on VPS
sudo journalctl -u newsletter -f | grep scheduler
```

### 2. Test Newsletter Generation

```bash
# Generate test newsletter
python -m app.cli generate-newsletter sports

# Send to yourself
curl -X POST http://yourdomain.com/api/subscribe \
  -H "Content-Type: application/json" \
  -d '{"email":"your-email@example.com","topic_slugs":["sports"],"frequency":"daily"}'
```

### 3. Setup Monitoring

#### Application Monitoring
```bash
# Install monitoring tools
pip install prometheus-fastapi-instrumentator

# Add to app/main.py
from prometheus_fastapi_instrumentator import Instrumentator

Instrumentator().instrument(app).expose(app)
```

#### Log Monitoring
```bash
# Setup log rotation
sudo nano /etc/logrotate.d/newsletter

/var/log/newsletter/*.log {
    daily
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 www-data www-data
    sharedscripts
}
```

### 4. Database Backups

**PostgreSQL Backup Script** (`/usr/local/bin/backup-newsletter-db.sh`):
```bash
#!/bin/bash
BACKUP_DIR="/var/backups/newsletter"
DATE=$(date +%Y%m%d_%H%M%S)
FILENAME="newsletter_db_$DATE.sql.gz"

mkdir -p $BACKUP_DIR
pg_dump -U newsletter newsletter_db | gzip > $BACKUP_DIR/$FILENAME

# Keep only last 30 days
find $BACKUP_DIR -name "newsletter_db_*.sql.gz" -mtime +30 -delete

echo "Backup completed: $FILENAME"
```

**Setup cron job**:
```bash
sudo crontab -e

# Add:
0 2 * * * /usr/local/bin/backup-newsletter-db.sh
```

### 5. Setup Alerts

**Email alerts for failed newsletters**:

Add to your monitoring:
```python
# app/services/newsletter_workflow.py
def _send_alert_email(subject, message):
    # Send alert to admin email
    pass

# Call on failures
if newsletter_run.status == "failed":
    _send_alert_email(
        "Newsletter Generation Failed",
        f"Failed to generate {topic.name} newsletter: {error}"
    )
```

## Security Hardening

### 1. Firewall Configuration
```bash
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable
```

### 2. Rate Limiting

Add to Nginx config:
```nginx
limit_req_zone $binary_remote_addr zone=newsletter:10m rate=10r/s;

server {
    location /api/subscribe {
        limit_req zone=newsletter burst=5;
        # ... other config
    }
}
```

### 3. Database Security
```sql
-- Restrict database user permissions
REVOKE ALL ON DATABASE newsletter_db FROM PUBLIC;
GRANT CONNECT ON DATABASE newsletter_db TO newsletter;
GRANT ALL ON ALL TABLES IN SCHEMA public TO newsletter;
```

### 4. API Key Security

Use environment-specific secrets:
- Use AWS Secrets Manager, HashiCorp Vault, or similar
- Never commit .env to git
- Rotate keys periodically

### 5. HTTPS Only
```nginx
# Redirect HTTP to HTTPS
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}
```

## Scaling Considerations

### Horizontal Scaling

For high-volume deployments:

1. **Separate API and Worker processes**
```bash
# API server
uvicorn app.main:app --workers 4

# Worker for scheduled jobs (separate container/server)
python -m app.scheduler_worker
```

2. **Use Redis for job queue**
```python
# Replace APScheduler with Celery + Redis
# More robust for distributed systems
```

3. **Database connection pooling**
```python
# In app/core/database.py
engine = create_engine(
    settings.DATABASE_URL,
    pool_size=20,
    max_overflow=40,
    pool_pre_ping=True,
)
```

### Performance Optimization

1. **Enable caching**
```python
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend

@app.on_event("startup")
async def startup():
    redis = aioredis.from_url("redis://localhost")
    FastAPICache.init(RedisBackend(redis), prefix="newsletter-cache")
```

2. **Database indexing**
```sql
CREATE INDEX idx_subscriptions_active ON subscriptions(is_active, frequency);
CREATE INDEX idx_email_logs_status ON email_logs(status, sent_at);
```

3. **Async news fetching**
```python
# Use asyncio for parallel RSS feed fetching
import asyncio
import aiohttp

async def fetch_feeds_parallel(feed_urls):
    async with aiohttp.ClientSession() as session:
        tasks = [fetch_feed(session, url) for url in feed_urls]
        return await asyncio.gather(*tasks)
```

## Monitoring & Maintenance

### Key Metrics to Monitor

1. **Application Metrics**
   - Newsletter generation success rate
   - Email delivery success rate
   - API response times
   - Scheduler job completion

2. **Infrastructure Metrics**
   - CPU usage
   - Memory usage
   - Disk space
   - Database connections

3. **Business Metrics**
   - Active subscribers
   - Subscription growth
   - Unsubscribe rate
   - Email open rates (via SendGrid)

### Maintenance Schedule

**Daily:**
- Check error logs
- Verify scheduled jobs ran
- Monitor email delivery rates

**Weekly:**
- Review newsletter generation stats
- Check database size
- Verify backups are working

**Monthly:**
- Update dependencies
- Review and rotate API keys
- Analyze cost and usage
- Clean old data

## Troubleshooting

### Common Issues

**1. Scheduler not running**
```bash
# Check if scheduler started
grep "scheduler started" /var/log/newsletter/app.log

# Manually trigger job
python -m app.cli run-newsletters --frequency daily
```

**2. Database connection errors**
```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Test connection
psql -U newsletter -d newsletter_db -h localhost
```

**3. Email delivery failures**
```bash
# Check SendGrid status
curl https://status.sendgrid.com/api/v2/status.json

# Review email logs
SELECT * FROM email_logs WHERE status = 'failed' ORDER BY created_at DESC LIMIT 10;
```

**4. High memory usage**
```bash
# Check process memory
ps aux | grep uvicorn

# Restart service
sudo systemctl restart newsletter
```

## Cost Estimation

**Example monthly costs for 1,000 subscribers:**

- OpenAI API (gpt-4o-mini): ~$5-10
- SendGrid (3,000 emails/month): $15
- VPS Hosting (DigitalOcean): $12
- Domain + SSL: $2

**Total: ~$34-39/month**

Scale linearly with subscriber count and newsletter frequency.

## Support & Updates

### Getting Updates
```bash
cd /var/www/newsletter-platform
git pull origin main
pip install -r requirements.txt
sudo systemctl restart newsletter
```

### Rolling Back
```bash
git log --oneline  # Find previous commit
git checkout <commit-hash>
sudo systemctl restart newsletter
```

---

For additional help, refer to the [README.md](README.md) or [QUICKSTART.md](QUICKSTART.md).
