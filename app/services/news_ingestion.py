"""News ingestion service - fetches news from RSS feeds and News API."""
import feedparser
import requests
from datetime import datetime
from typing import List, Dict, Any, Optional
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class NewsArticle:
    """Data class for a news article."""

    def __init__(
        self,
        title: str,
        url: str,
        description: Optional[str] = None,
        content: Optional[str] = None,
        source: Optional[str] = None,
        published_at: Optional[datetime] = None,
    ):
        self.title = title
        self.url = url
        self.description = description or ""
        self.content = content or description or ""
        self.source = source or "Unknown"
        self.published_at = published_at or datetime.utcnow()

    def __repr__(self):
        return f"<NewsArticle(title={self.title[:50]}, source={self.source})>"


class NewsIngestionService:
    """Service for fetching news from various sources."""

    def __init__(self):
        self.news_api_key = settings.NEWS_API_KEY

    def fetch_from_rss(self, feed_url: str, start_date: datetime, end_date: datetime) -> List[NewsArticle]:
        """
        Fetch articles from an RSS feed.

        Args:
            feed_url: RSS feed URL
            start_date: Filter articles after this date
            end_date: Filter articles before this date

        Returns:
            List of NewsArticle objects
        """
        articles = []
        try:
            logger.info(f"Fetching RSS feed: {feed_url}")
            feed = feedparser.parse(feed_url)

            for entry in feed.entries:
                # Parse published date
                published_at = None
                if hasattr(entry, "published_parsed") and entry.published_parsed:
                    published_at = datetime(*entry.published_parsed[:6])
                elif hasattr(entry, "updated_parsed") and entry.updated_parsed:
                    published_at = datetime(*entry.updated_parsed[:6])

                # Filter by date range
                if published_at and (published_at < start_date or published_at > end_date):
                    continue

                # Extract article data
                title = entry.get("title", "No Title")
                url = entry.get("link", "")
                description = entry.get("summary", "") or entry.get("description", "")
                content = entry.get("content", [{}])[0].get("value", description) if hasattr(entry, "content") else description
                source = feed.feed.get("title", "RSS Feed")

                if url:  # Only add if we have a valid URL
                    article = NewsArticle(
                        title=title,
                        url=url,
                        description=description,
                        content=content,
                        source=source,
                        published_at=published_at,
                    )
                    articles.append(article)

            logger.info(f"Fetched {len(articles)} articles from {feed_url}")

        except Exception as e:
            logger.error(f"Error fetching RSS feed {feed_url}: {e}")

        return articles

    def fetch_from_news_api(
        self, query: str, start_date: datetime, end_date: datetime, language: str = "en"
    ) -> List[NewsArticle]:
        """
        Fetch articles from News API.

        Args:
            query: Search query
            start_date: Filter articles after this date
            end_date: Filter articles before this date
            language: Language code (default: 'en')

        Returns:
            List of NewsArticle objects
        """
        if not self.news_api_key:
            logger.warning("News API key not configured, skipping News API fetch")
            return []

        articles = []
        try:
            logger.info(f"Fetching from News API with query: {query}")

            # News API expects dates in ISO format (YYYY-MM-DD)
            from_date = start_date.strftime("%Y-%m-%d")
            to_date = end_date.strftime("%Y-%m-%d")

            url = "https://newsapi.org/v2/everything"
            params = {
                "q": query,
                "from": from_date,
                "to": to_date,
                "language": language,
                "sortBy": "publishedAt",
                "apiKey": self.news_api_key,
                "pageSize": 100,  # Maximum allowed
            }

            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()

            if data.get("status") == "ok":
                for item in data.get("articles", []):
                    # Parse published date (make timezone-naive to match RSS feeds)
                    published_at = None
                    if item.get("publishedAt"):
                        try:
                            # Parse and convert to naive datetime
                            dt = datetime.fromisoformat(item["publishedAt"].replace("Z", "+00:00"))
                            published_at = dt.replace(tzinfo=None)
                        except:
                            pass

                    article = NewsArticle(
                        title=item.get("title", "No Title"),
                        url=item.get("url", ""),
                        description=item.get("description", ""),
                        content=item.get("content", "") or item.get("description", ""),
                        source=item.get("source", {}).get("name", "News API"),
                        published_at=published_at,
                    )
                    articles.append(article)

                logger.info(f"Fetched {len(articles)} articles from News API")
            else:
                logger.error(f"News API error: {data.get('message')}")

        except Exception as e:
            logger.error(f"Error fetching from News API: {e}")

        return articles

    def fetch_news_for_topic(
        self, topic_name: str, rss_feeds: List[str], news_api_query: Optional[str], start_date: datetime, end_date: datetime
    ) -> List[NewsArticle]:
        """
        Fetch news for a topic from all configured sources.

        Args:
            topic_name: Name of the topic
            rss_feeds: List of RSS feed URLs
            news_api_query: News API query string
            start_date: Start of date range
            end_date: End of date range

        Returns:
            Deduplicated list of NewsArticle objects
        """
        all_articles = []

        # Fetch from RSS feeds
        if rss_feeds:
            for feed_url in rss_feeds:
                articles = self.fetch_from_rss(feed_url, start_date, end_date)
                all_articles.extend(articles)

        # Fetch from News API
        if news_api_query:
            articles = self.fetch_from_news_api(news_api_query, start_date, end_date)
            all_articles.extend(articles)

        # Deduplicate by URL
        unique_articles = self._deduplicate_articles(all_articles)

        logger.info(f"Total unique articles for {topic_name}: {len(unique_articles)}")
        return unique_articles

    def _deduplicate_articles(self, articles: List[NewsArticle]) -> List[NewsArticle]:
        """
        Remove duplicate articles based on URL.

        Args:
            articles: List of articles

        Returns:
            Deduplicated list
        """
        seen_urls = set()
        unique_articles = []

        for article in articles:
            if article.url not in seen_urls:
                seen_urls.add(article.url)
                unique_articles.append(article)

        return unique_articles
