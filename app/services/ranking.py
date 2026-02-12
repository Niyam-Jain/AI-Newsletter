"""Article ranking service - ranks articles by importance and relevance."""
from typing import List, Tuple
from datetime import datetime
import logging
from app.services.news_ingestion import NewsArticle

logger = logging.getLogger(__name__)


class RankingService:
    """Service for ranking news articles by importance and relevance."""

    def __init__(self):
        pass

    def rank_articles(self, articles: List[NewsArticle], max_articles: int = 10) -> List[Tuple[NewsArticle, float]]:
        """
        Rank articles and return top N with scores.

        Ranking is based on:
        1. Recency (newer articles score higher)
        2. Content length (more substantial articles score higher)
        3. Source reputation (can be enhanced with source scoring)
        4. Title quality (presence of key terms)

        Args:
            articles: List of news articles
            max_articles: Maximum number of articles to return

        Returns:
            List of tuples (article, score) sorted by score descending
        """
        if not articles:
            return []

        scored_articles = []

        for article in articles:
            score = self._calculate_article_score(article)
            scored_articles.append((article, score))

        # Sort by score descending
        scored_articles.sort(key=lambda x: x[1], reverse=True)

        # Return top N articles
        top_articles = scored_articles[:max_articles]

        logger.info(f"Ranked {len(articles)} articles, selected top {len(top_articles)}")

        return top_articles

    def _calculate_article_score(self, article: NewsArticle) -> float:
        """
        Calculate relevance score for an article using heuristics.

        Args:
            article: News article

        Returns:
            Score (higher is better)
        """
        score = 0.0

        # 1. Recency score (0-40 points)
        # Articles from the last 24 hours get higher scores
        if article.published_at:
            age_hours = (datetime.utcnow() - article.published_at).total_seconds() / 3600
            if age_hours < 6:
                score += 40
            elif age_hours < 12:
                score += 30
            elif age_hours < 24:
                score += 20
            else:
                # Decay score for older articles
                score += max(0, 20 - (age_hours / 24) * 2)

        # 2. Content quality score (0-30 points)
        content_length = len(article.content)
        if content_length > 1000:
            score += 30
        elif content_length > 500:
            score += 20
        elif content_length > 200:
            score += 10

        # 3. Title quality score (0-20 points)
        title_length = len(article.title.split())
        if 8 <= title_length <= 20:  # Good title length
            score += 15
        elif 5 <= title_length <= 25:
            score += 10

        # Bonus for descriptive titles (not clickbait)
        clickbait_words = ["shocking", "unbelievable", "you won't believe", "what happens next"]
        if not any(word in article.title.lower() for word in clickbait_words):
            score += 5

        # 4. Source score (0-10 points)
        # This can be enhanced with a source reputation database
        reputable_sources = [
            "reuters", "ap news", "bbc", "bloomberg", "financial times",
            "wall street journal", "new york times", "washington post", "the guardian"
        ]
        source_lower = article.source.lower()
        if any(rep in source_lower for rep in reputable_sources):
            score += 10
        else:
            score += 5  # Default source score

        return score

    def select_top_articles(
        self, articles: List[NewsArticle], min_articles: int = 5, max_articles: int = 10
    ) -> List[Tuple[NewsArticle, float]]:
        """
        Select top articles ensuring minimum and maximum bounds.

        Args:
            articles: List of articles to rank
            min_articles: Minimum number of articles to return
            max_articles: Maximum number of articles to return

        Returns:
            List of (article, score) tuples
        """
        ranked = self.rank_articles(articles, max_articles)

        # If we don't have enough articles, return what we have
        if len(ranked) < min_articles:
            logger.warning(f"Only {len(ranked)} articles available, less than minimum {min_articles}")

        return ranked
