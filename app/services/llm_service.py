"""LLM service for newsletter summarization and formatting using Google Gemini."""
from typing import List, Dict, Any, Tuple
import google.generativeai as genai
import logging
from app.core.config import settings
from app.services.news_ingestion import NewsArticle

logger = logging.getLogger(__name__)


class LLMService:
    """Service for generating newsletter content using Google Gemini LLM."""

    def __init__(self):
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(settings.LLM_MODEL)
        self.temperature = settings.LLM_TEMPERATURE
        self.max_tokens = settings.LLM_MAX_TOKENS

    def generate_newsletter_content(
        self, topic_name: str, articles: List[Tuple[NewsArticle, float]], frequency: str
    ) -> Dict[str, Any]:
        """
        Generate complete newsletter content including subject, intro, and article summaries.

        Args:
            topic_name: Name of the newsletter topic
            articles: List of (article, score) tuples
            frequency: 'daily' or 'weekly'

        Returns:
            Dictionary with subject_line, introduction, and article_summaries
        """
        logger.info(f"Generating newsletter content for {topic_name} ({frequency})")

        # Generate subject line
        subject_line = self._generate_subject_line(topic_name, frequency)

        # Generate introduction
        introduction = self._generate_introduction(topic_name, frequency, len(articles))

        # Generate summaries for each article
        article_summaries = []
        for idx, (article, score) in enumerate(articles, 1):
            summary = self._generate_article_summary(article, idx)
            article_summaries.append(summary)

        return {
            "subject_line": subject_line,
            "introduction": introduction,
            "article_summaries": article_summaries,
        }

    def _generate_subject_line(self, topic_name: str, frequency: str) -> str:
        """
        Generate a catchy subject line for the newsletter.

        Args:
            topic_name: Topic name
            frequency: 'daily' or 'weekly'

        Returns:
            Subject line string
        """
        prompt = f"""Generate a compelling email subject line for a {frequency} newsletter about {topic_name}.

Requirements:
- Keep it under 60 characters
- Make it engaging and professional
- Include the topic name
- Indicate the time period ({frequency})
- No clickbait

Return only the subject line, nothing else."""

        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=self.temperature,
                    max_output_tokens=100,
                )
            )
            subject_line = response.text.strip().strip('"')
            logger.info(f"Generated subject line: {subject_line}")
            return subject_line
        except Exception as e:
            logger.error(f"Error generating subject line: {e}")
            # Fallback subject line
            period = "Today" if frequency == "daily" else "This Week"
            return f"{topic_name} Newsletter - {period}'s Top Stories"

    def _generate_introduction(self, topic_name: str, frequency: str, num_articles: int) -> str:
        """
        Generate an introduction paragraph for the newsletter.

        Args:
            topic_name: Topic name
            frequency: 'daily' or 'weekly'
            num_articles: Number of articles in the newsletter

        Returns:
            Introduction text
        """
        period = "today" if frequency == "daily" else "this week"
        prompt = f"""Write a brief, engaging introduction (2-3 sentences) for a {frequency} newsletter about {topic_name}.

Context:
- This newsletter covers the top {num_articles} stories from {period}
- Tone: Professional but friendly
- Purpose: Welcome readers and set context

Return only the introduction text, no extra formatting."""

        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=self.temperature,
                    max_output_tokens=200,
                )
            )
            introduction = response.text.strip()
            logger.info("Generated introduction")
            return introduction
        except Exception as e:
            logger.error(f"Error generating introduction: {e}")
            # Fallback introduction
            return f"Welcome to your {frequency} {topic_name} newsletter! Here are the top {num_articles} stories from {period}."

    def _generate_article_summary(self, article: NewsArticle, position: int) -> Dict[str, str]:
        """
        Generate a summary and "why this matters" section for an article.

        Args:
            article: News article
            position: Position in newsletter (for numbering)

        Returns:
            Dictionary with summary and why_matters
        """
        prompt = f"""Summarize this news article in a clear, concise way for a newsletter.

Article Title: {article.title}
Article Content: {article.content[:1500]}

Generate TWO sections:

1. SUMMARY: 2-3 bullet points covering the key facts (each bullet should be one clear sentence)
2. WHY IT MATTERS: One sentence explaining why this story is significant

Format your response exactly like this:
SUMMARY:
• [bullet point 1]
• [bullet point 2]
• [bullet point 3]

WHY IT MATTERS:
[One sentence explanation]"""

        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=self.temperature,
                    max_output_tokens=self.max_tokens,
                )
            )

            content = response.text.strip()

            # Parse the response
            summary = ""
            why_matters = ""

            if "SUMMARY:" in content and "WHY IT MATTERS:" in content:
                parts = content.split("WHY IT MATTERS:")
                summary = parts[0].replace("SUMMARY:", "").strip()
                why_matters = parts[1].strip()
            else:
                # Fallback: use the whole response as summary
                summary = content
                why_matters = "This story represents a significant development in the field."

            logger.info(f"Generated summary for article {position}")

            return {
                "title": article.title,
                "url": article.url,
                "source": article.source,
                "summary": summary,
                "why_matters": why_matters,
            }

        except Exception as e:
            logger.error(f"Error generating article summary: {e}")
            # Fallback summary
            return {
                "title": article.title,
                "url": article.url,
                "source": article.source,
                "summary": article.description[:300] if article.description else "No summary available.",
                "why_matters": "This story represents a significant development.",
            }

    def format_newsletter_html(
        self, topic_name: str, subject_line: str, introduction: str, article_summaries: List[Dict[str, str]], unsubscribe_url: str
    ) -> str:
        """
        Format newsletter content as HTML email.

        Args:
            topic_name: Topic name
            subject_line: Email subject line
            introduction: Introduction paragraph
            article_summaries: List of article summary dictionaries
            unsubscribe_url: Unsubscribe link URL

        Returns:
            HTML string
        """
        # Build articles HTML
        articles_html = ""
        for idx, article in enumerate(article_summaries, 1):
            articles_html += f"""
            <div style="margin-bottom: 30px; padding-bottom: 20px; border-bottom: 1px solid #e0e0e0;">
                <h2 style="color: #2c3e50; font-size: 20px; margin-bottom: 10px;">
                    {idx}. <a href="{article['url']}" style="color: #3498db; text-decoration: none;">{article['title']}</a>
                </h2>
                <p style="color: #7f8c8d; font-size: 14px; margin-bottom: 10px;">
                    <em>Source: {article['source']}</em>
                </p>
                <div style="color: #34495e; font-size: 15px; line-height: 1.6; margin-bottom: 10px;">
                    {article['summary']}
                </div>
                <div style="background-color: #ecf0f1; padding: 12px; border-left: 4px solid #3498db; margin-top: 10px;">
                    <strong style="color: #2c3e50;">Why it matters:</strong>
                    <span style="color: #34495e;">{article['why_matters']}</span>
                </div>
            </div>
            """

        # Complete HTML template
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>{subject_line}</title>
        </head>
        <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
                     line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; padding: 20px; background-color: #f9f9f9;">

            <div style="background-color: #ffffff; padding: 30px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                <!-- Header -->
                <div style="text-align: center; margin-bottom: 30px; padding-bottom: 20px; border-bottom: 3px solid #3498db;">
                    <h1 style="color: #2c3e50; font-size: 28px; margin: 0;">
                        {topic_name} Newsletter
                    </h1>
                    <p style="color: #7f8c8d; margin-top: 5px; font-size: 14px;">
                        Powered by AI • Curated for You
                    </p>
                </div>

                <!-- Introduction -->
                <div style="background-color: #f8f9fa; padding: 20px; border-radius: 5px; margin-bottom: 30px;">
                    <p style="color: #2c3e50; font-size: 16px; margin: 0; line-height: 1.6;">
                        {introduction}
                    </p>
                </div>

                <!-- Articles -->
                {articles_html}

                <!-- Footer -->
                <div style="margin-top: 40px; padding-top: 20px; border-top: 2px solid #e0e0e0; text-align: center;">
                    <p style="color: #7f8c8d; font-size: 14px; margin-bottom: 10px;">
                        You're receiving this because you subscribed to {topic_name} updates.
                    </p>
                    <p style="color: #7f8c8d; font-size: 13px;">
                        <a href="{unsubscribe_url}" style="color: #e74c3c; text-decoration: none;">
                            Unsubscribe from this topic
                        </a>
                    </p>
                    <p style="color: #95a5a6; font-size: 12px; margin-top: 15px;">
                        © {topic_name} Newsletter • AI-Powered News Curation
                    </p>
                </div>
            </div>
        </body>
        </html>
        """

        return html
