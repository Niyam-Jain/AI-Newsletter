# Database Schema

Complete database schema for the AI Newsletter Platform.

## Entity Relationship Diagram

```
┌─────────────────┐
│     Users       │
├─────────────────┤
│ id (PK)         │
│ email (UQ)      │
│ unsubscribe_    │
│   token (UQ)    │
│ is_active       │
│ created_at      │
│ updated_at      │
└────────┬────────┘
         │
         │ 1:N
         │
┌────────▼─────────────┐         ┌─────────────────┐
│   Subscriptions      │   N:1   │     Topics      │
├──────────────────────┤◄────────┤─────────────────┤
│ id (PK)              │         │ id (PK)         │
│ user_id (FK)         │         │ name (UQ)       │
│ topic_id (FK)        │         │ slug (UQ)       │
│ frequency            │         │ description     │
│ is_active            │         │ rss_feeds       │
│ created_at           │         │ news_api_query  │
│ updated_at           │         │ is_active       │
└──────────────────────┘         │ created_at      │
                                  │ updated_at      │
                                  └────────┬────────┘
                                           │
                                           │ 1:N
                                           │
                        ┌──────────────────▼──────────┐
                        │    NewsletterRuns           │
                        ├─────────────────────────────┤
                        │ id (PK)                     │
                        │ topic_id (FK)               │
                        │ frequency                   │
                        │ status                      │
                        │ period_start                │
                        │ period_end                  │
                        │ subject_line                │
                        │ introduction                │
                        │ html_content                │
                        │ error_message               │
                        │ created_at                  │
                        │ updated_at                  │
                        └────────┬────────────────────┘
                                 │
                  ┌──────────────┼──────────────┐
                  │ 1:N          │ 1:N          │
                  │              │              │
     ┌────────────▼────────┐    │    ┌─────────▼──────────┐
     │  NewsletterItems    │    │    │    EmailLogs       │
     ├─────────────────────┤    │    ├────────────────────┤
     │ id (PK)             │    │    │ id (PK)            │
     │ newsletter_run_id   │    │    │ user_id (FK)       │
     │   (FK)              │    │    │ newsletter_run_id  │
     │ title               │    │    │   (FK)             │
     │ url                 │    │    │ recipient_email    │
     │ source              │    │    │ subject            │
     │ published_at        │    │    │ status             │
     │ description         │    │    │ provider_message_  │
     │ content             │    │    │   id               │
     │ rank_score          │    │    │ error_message      │
     │ summary             │    │    │ sent_at            │
     │ why_matters         │    │    │ created_at         │
     │ display_order       │    │    │ updated_at         │
     │ created_at          │    │    └────────────────────┘
     │ updated_at          │    │
     └─────────────────────┘    │
                                │
                                │ N:1
                                │
                        ┌───────▼────────┐
                        │     Users      │
                        │  (FK relation) │
                        └────────────────┘
```

## Table Definitions

### Users

Stores newsletter subscribers.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY | Auto-incrementing ID |
| email | VARCHAR(255) | UNIQUE, NOT NULL | User email address |
| unsubscribe_token | VARCHAR(64) | UNIQUE, NOT NULL | Secure token for unsubscribe links |
| is_active | BOOLEAN | NOT NULL, DEFAULT TRUE | Whether account is active |
| created_at | TIMESTAMP | NOT NULL | Account creation time |
| updated_at | TIMESTAMP | NOT NULL | Last update time |

**Indexes:**
- Primary key on `id`
- Unique index on `email`
- Index on `unsubscribe_token`

### Topics

Newsletter topics/categories.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY | Auto-incrementing ID |
| name | VARCHAR(100) | UNIQUE, NOT NULL | Display name |
| slug | VARCHAR(100) | UNIQUE, NOT NULL | URL-friendly identifier |
| description | TEXT | NULL | Topic description |
| rss_feeds | TEXT | NULL | JSON array of RSS feed URLs |
| news_api_query | VARCHAR(255) | NULL | News API search query |
| is_active | BOOLEAN | NOT NULL, DEFAULT TRUE | Whether topic is active |
| created_at | TIMESTAMP | NOT NULL | Creation time |
| updated_at | TIMESTAMP | NOT NULL | Last update time |

**Indexes:**
- Primary key on `id`
- Unique index on `name`
- Unique index on `slug`

**Example rss_feeds:**
```json
[
  "https://feeds.bbci.co.uk/news/world/rss.xml",
  "https://rss.nytimes.com/services/xml/rss/nyt/World.xml"
]
```

### Subscriptions

Links users to topics with frequency preferences.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY | Auto-incrementing ID |
| user_id | INTEGER | FK(users.id), NOT NULL | Reference to user |
| topic_id | INTEGER | FK(topics.id), NOT NULL | Reference to topic |
| frequency | VARCHAR(20) | NOT NULL, DEFAULT 'daily' | 'daily' or 'weekly' |
| is_active | BOOLEAN | NOT NULL, DEFAULT TRUE | Whether subscription is active |
| created_at | TIMESTAMP | NOT NULL | Subscription creation time |
| updated_at | TIMESTAMP | NOT NULL | Last update time |

**Constraints:**
- UNIQUE constraint on (user_id, topic_id)
- CASCADE delete on user deletion
- CASCADE delete on topic deletion

**Indexes:**
- Primary key on `id`
- Index on `user_id`
- Index on `topic_id`
- Unique index on (user_id, topic_id)

### NewsletterRuns

Represents a single newsletter generation for a topic.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY | Auto-incrementing ID |
| topic_id | INTEGER | FK(topics.id), NOT NULL | Reference to topic |
| frequency | VARCHAR(20) | NOT NULL | 'daily' or 'weekly' |
| status | VARCHAR(20) | NOT NULL, DEFAULT 'pending' | 'pending', 'processing', 'completed', 'failed' |
| period_start | TIMESTAMP | NOT NULL | Start of covered period |
| period_end | TIMESTAMP | NOT NULL | End of covered period |
| subject_line | VARCHAR(255) | NULL | Generated email subject |
| introduction | TEXT | NULL | Generated introduction |
| html_content | TEXT | NULL | Complete HTML newsletter |
| error_message | TEXT | NULL | Error details if failed |
| created_at | TIMESTAMP | NOT NULL | Creation time |
| updated_at | TIMESTAMP | NOT NULL | Last update time |

**Indexes:**
- Primary key on `id`
- Index on `topic_id`
- Index on `status`
- Index on `created_at`

### NewsletterItems

Individual articles in a newsletter.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY | Auto-incrementing ID |
| newsletter_run_id | INTEGER | FK(newsletter_runs.id), NOT NULL | Reference to newsletter run |
| title | VARCHAR(500) | NOT NULL | Article title |
| url | TEXT | NOT NULL | Article URL |
| source | VARCHAR(255) | NULL | Article source |
| published_at | TIMESTAMP | NULL | Original publication time |
| description | TEXT | NULL | Original description |
| content | TEXT | NULL | Original article content |
| rank_score | FLOAT | NULL | Ranking score |
| summary | TEXT | NULL | LLM-generated summary |
| why_matters | TEXT | NULL | LLM-generated explanation |
| display_order | INTEGER | NOT NULL | Order in newsletter (1-10) |
| created_at | TIMESTAMP | NOT NULL | Creation time |
| updated_at | TIMESTAMP | NOT NULL | Last update time |

**Constraints:**
- CASCADE delete on newsletter_run deletion

**Indexes:**
- Primary key on `id`
- Index on `newsletter_run_id`
- Index on `display_order`

### EmailLogs

Tracks email delivery status.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY | Auto-incrementing ID |
| user_id | INTEGER | FK(users.id), NOT NULL | Reference to user |
| newsletter_run_id | INTEGER | FK(newsletter_runs.id), NOT NULL | Reference to newsletter |
| recipient_email | VARCHAR(255) | NOT NULL | Email address sent to |
| subject | VARCHAR(255) | NOT NULL | Email subject line |
| status | VARCHAR(20) | NOT NULL, DEFAULT 'pending' | 'pending', 'sent', 'failed', 'bounced' |
| provider_message_id | VARCHAR(255) | NULL | SendGrid message ID |
| error_message | TEXT | NULL | Error details if failed |
| sent_at | TIMESTAMP | NULL | When email was sent |
| created_at | TIMESTAMP | NOT NULL | Log creation time |
| updated_at | TIMESTAMP | NOT NULL | Last update time |

**Constraints:**
- CASCADE delete on user deletion
- CASCADE delete on newsletter_run deletion

**Indexes:**
- Primary key on `id`
- Index on `user_id`
- Index on `newsletter_run_id`
- Index on `status`
- Index on `sent_at`

## Sample Queries

### Get all active subscriptions for a user

```sql
SELECT
    s.id,
    s.frequency,
    t.name as topic_name,
    t.slug as topic_slug
FROM subscriptions s
JOIN topics t ON s.topic_id = t.id
JOIN users u ON s.user_id = u.id
WHERE u.email = 'user@example.com'
  AND s.is_active = TRUE;
```

### Get subscribers for daily sports newsletter

```sql
SELECT
    u.email,
    u.unsubscribe_token
FROM users u
JOIN subscriptions s ON u.id = s.user_id
JOIN topics t ON s.topic_id = t.id
WHERE t.slug = 'sports'
  AND s.frequency = 'daily'
  AND s.is_active = TRUE
  AND u.is_active = TRUE;
```

### Get newsletter statistics for last 7 days

```sql
SELECT
    DATE(nr.created_at) as date,
    t.name as topic,
    nr.frequency,
    COUNT(DISTINCT nr.id) as newsletters_sent,
    COUNT(DISTINCT el.id) as total_emails,
    SUM(CASE WHEN el.status = 'sent' THEN 1 ELSE 0 END) as emails_sent,
    SUM(CASE WHEN el.status = 'failed' THEN 1 ELSE 0 END) as emails_failed
FROM newsletter_runs nr
JOIN topics t ON nr.topic_id = t.id
LEFT JOIN email_logs el ON nr.id = el.newsletter_run_id
WHERE nr.created_at >= NOW() - INTERVAL '7 days'
  AND nr.status = 'completed'
GROUP BY DATE(nr.created_at), t.name, nr.frequency
ORDER BY date DESC, topic;
```

### Get top articles from last newsletter

```sql
SELECT
    ni.title,
    ni.source,
    ni.url,
    ni.rank_score,
    ni.display_order
FROM newsletter_items ni
JOIN newsletter_runs nr ON ni.newsletter_run_id = nr.id
JOIN topics t ON nr.topic_id = t.id
WHERE t.slug = 'sports'
  AND nr.status = 'completed'
ORDER BY nr.created_at DESC, ni.display_order
LIMIT 10;
```

## Data Retention

Consider implementing data retention policies:

- **EmailLogs**: Keep for 90 days (compliance)
- **NewsletterRuns**: Keep for 1 year (analytics)
- **NewsletterItems**: Keep for 1 year (reference)
- **Inactive Users**: Archive after 2 years of no activity

Example cleanup query:

```sql
-- Delete old email logs (90 days)
DELETE FROM email_logs
WHERE created_at < NOW() - INTERVAL '90 days';

-- Delete old newsletter runs (1 year)
DELETE FROM newsletter_runs
WHERE created_at < NOW() - INTERVAL '1 year'
  AND status IN ('completed', 'failed');
```

## Performance Considerations

1. **Indexes**: All foreign keys are indexed
2. **Partitioning**: Consider partitioning email_logs by date for large volumes
3. **Archival**: Move old data to archive tables
4. **Caching**: Cache active topics and subscription counts
5. **Batch Operations**: Use bulk inserts for newsletter items

## Migration Strategy

For schema changes, use Alembic:

```bash
# Create migration
alembic revision --autogenerate -m "Add new field"

# Apply migration
alembic upgrade head

# Rollback
alembic downgrade -1
```
