"""Article generator for creating articles from templates and search data."""

from typing import Dict, Any, List, Optional
import logging
from datetime import datetime
from .template_engine import TemplateEngine

logger = logging.getLogger(__name__)


class ArticleGenerator:
    """Generates articles from templates and search data."""

    def __init__(
        self,
        template_engine: Optional[TemplateEngine] = None,
        min_word_count: int = 500,
    ):
        """
        Initialize article generator.

        Args:
            template_engine: TemplateEngine instance
            min_word_count: Minimum word count for articles
        """
        self.template_engine = template_engine or TemplateEngine()
        self.min_word_count = min_word_count
        logger.info(f"ArticleGenerator initialized with min_word_count={min_word_count}")

    def generate(
        self,
        template_name: str,
        search_data: Dict[str, Any],
        article_config: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Generate an article from template and search data.

        Args:
            template_name: Name of the template to use
            search_data: Search data extracted from search results
            article_config: Additional configuration (title, author, etc.)

        Returns:
            Dictionary containing article data
        """
        logger.info(f"Generating article with template: {template_name}")

        # Prepare context
        context = self._prepare_context(search_data, article_config)

        # Render template
        content = self.template_engine.render(template_name, context)

        # Validate article
        word_count = self._count_words(content)
        if word_count < self.min_word_count:
            logger.warning(
                f"Article word count ({word_count}) below minimum ({self.min_word_count})"
            )

        # Prepare article data
        article = {
            "title": context.get("title", "Untitled Article"),
            "content": content,
            "excerpt": context.get("excerpt", ""),
            "author": context.get("author", ""),
            "date": context.get("date", datetime.now().isoformat()),
            "meta": {
                "template": template_name,
                "word_count": word_count,
                "generated_at": datetime.now().isoformat(),
            },
        }

        logger.info(
            f"Article generated: '{article['title']}' ({word_count} words)"
        )
        return article

    def _prepare_context(
        self,
        search_data: Dict[str, Any],
        article_config: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Prepare template context from search data and config.

        Args:
            search_data: Extracted search information
            article_config: Additional article configuration

        Returns:
            Context dictionary for template rendering
        """
        context = {
            # Search data
            "search_summary": search_data.get("summary", ""),
            "search_results": search_data.get("snippets", []),
            "sources": search_data.get("sources", []),
            "total_sources": search_data.get("total_results", 0),
            # Metadata
            "generated_date": datetime.now().strftime("%Y-%m-%d"),
            "current_year": datetime.now().year,
        }

        # Add article config
        if article_config:
            context.update(article_config)

        # Generate excerpt if not provided
        if "excerpt" not in context and "summary" in search_data:
            context["excerpt"] = self._generate_excerpt(search_data["summary"])

        return context

    def _generate_excerpt(self, text: str, max_length: int = 160) -> str:
        """
        Generate an excerpt from text.

        Args:
            text: Source text
            max_length: Maximum excerpt length

        Returns:
            Excerpt string
        """
        if len(text) <= max_length:
            return text

        # Find last complete sentence within limit
        excerpt = text[:max_length]
        last_period = excerpt.rfind(".")

        if last_period > 0:
            excerpt = excerpt[: last_period + 1]
        else:
            # Find last space and add ellipsis
            last_space = excerpt.rfind(" ")
            if last_space > 0:
                excerpt = excerpt[:last_space] + "..."

        return excerpt

    def _count_words(self, html_content: str) -> int:
        """
        Count words in HTML content.

        Args:
            html_content: HTML string

        Returns:
            Word count
        """
        # Simple word count (remove HTML tags and count)
        import re

        text = re.sub(r"<[^>]+>", " ", html_content)
        words = text.split()
        return len(words)

    def validate_article(self, article: Dict[str, Any]) -> List[str]:
        """
        Validate article content.

        Args:
            article: Article dictionary

        Returns:
            List of validation errors (empty if valid)
        """
        errors = []

        # Check required fields
        required_fields = ["title", "content"]
        for field in required_fields:
            if not article.get(field):
                errors.append(f"Missing required field: {field}")

        # Check word count
        word_count = article.get("meta", {}).get("word_count", 0)
        if word_count < self.min_word_count:
            errors.append(
                f"Word count ({word_count}) below minimum ({self.min_word_count})"
            )

        # Check content is not empty
        if article.get("content", "").strip() == "":
            errors.append("Article content is empty")

        return errors
