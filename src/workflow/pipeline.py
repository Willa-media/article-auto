"""
Main workflow pipeline for article automation.

This module orchestrates the complete workflow:
1. Search for information
2. Generate article from template
3. Publish to WordPress
"""

from typing import Dict, Any, Optional, List
import logging
from datetime import datetime
from pathlib import Path
import json

from ..search.search_service import SearchService
from ..article.generator import ArticleGenerator
from ..article.template_engine import TemplateEngine
from ..wordpress.publisher import WordPressPublisher
from ..github.github_service import GitHubService
from ..config import config

logger = logging.getLogger(__name__)


class ArticlePipeline:
    """
    Main pipeline for automated article creation and publishing.

    This class coordinates the entire workflow from search to publication.
    """

    def __init__(
        self,
        wordpress_url: Optional[str] = None,
        wordpress_username: Optional[str] = None,
        wordpress_password: Optional[str] = None,
        template_directory: Optional[str] = None,
    ):
        """
        Initialize the article pipeline.

        Args:
            wordpress_url: WordPress site URL (defaults to config)
            wordpress_username: WordPress username (defaults to config)
            wordpress_password: WordPress password (defaults to config)
            template_directory: Template directory path (defaults to config)
        """
        # Initialize services
        self.search_service = SearchService(
            max_results=config.get("search.max_results", 10)
        )

        template_dir = template_directory or config.get(
            "article.template_directory", "templates"
        )
        self.template_engine = TemplateEngine(template_directory=template_dir)

        self.article_generator = ArticleGenerator(
            template_engine=self.template_engine,
            min_word_count=config.get("article.min_word_count", 500),
        )

        # Initialize WordPress publisher if credentials provided
        self.publisher = None
        if wordpress_url and wordpress_username and wordpress_password:
            self.publisher = WordPressPublisher(
                url=wordpress_url,
                username=wordpress_username,
                password=wordpress_password,
                default_status=config.get("wordpress.default_status", "draft"),
                default_category=config.get("wordpress.default_category", "Articles"),
            )
        elif config.wordpress_url:
            self.publisher = WordPressPublisher(
                url=config.wordpress_url,
                username=config.wordpress_username,
                password=config.wordpress_password,
                default_status=config.get("wordpress.default_status", "draft"),
                default_category=config.get("wordpress.default_category", "Articles"),
            )

        # Initialize GitHub service
        self.github_service = GitHubService(token=config.github_token)

        logger.info("ArticlePipeline initialized")

    def run(
        self,
        search_query: str,
        template_name: str,
        article_config: Optional[Dict[str, Any]] = None,
        post_config: Optional[Dict[str, Any]] = None,
        publish: bool = False,
        save_to_file: bool = False,
        output_dir: str = "output",
        github_repo: Optional[str] = None,
        github_files: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Run the complete article pipeline.

        Args:
            search_query: Search query string
            template_name: Name of the template to use
            article_config: Configuration for article generation
            post_config: Configuration for WordPress post
            publish: Whether to publish to WordPress
            save_to_file: Whether to save article to file
            output_dir: Directory to save output files
            github_repo: GitHub repository in 'owner/repo' format (public or private)
            github_files: Additional file paths within the repo to include

        Returns:
            Dictionary with pipeline results
        """
        logger.info(f"Starting pipeline for query: '{search_query}'")

        result = {
            "success": False,
            "search_query": search_query,
            "template": template_name,
            "timestamp": datetime.now().isoformat(),
        }

        try:
            # Step 1: Gather content
            if github_repo:
                logger.info(f"Step 1: Fetching content from GitHub repo '{github_repo}'...")
                search_data = self._fetch_github_content(github_repo, github_files)
                result["github_repo"] = github_repo
                result["is_private_repo"] = search_data.get("is_private", False)
                result["search_results_count"] = search_data.get("total_results", 0)
            else:
                logger.info("Step 1: Performing search...")
                # Note: In actual usage with Claude Code, search results would be
                # passed directly from WebSearch tool
                search_results = self._mock_search(search_query)
                parsed_results = self.search_service.parse_search_results(search_results)
                search_data = self.search_service.extract_key_information(parsed_results)
                result["search_results_count"] = len(parsed_results)

            # Step 2: Generate Article
            logger.info("Step 2: Generating article...")
            article = self.article_generator.generate(
                template_name=template_name,
                search_data=search_data,
                article_config=article_config,
            )

            # Validate article
            validation_errors = self.article_generator.validate_article(article)
            if validation_errors:
                logger.warning(f"Article validation warnings: {validation_errors}")
                result["validation_warnings"] = validation_errors

            result["article"] = {
                "title": article["title"],
                "word_count": article["meta"]["word_count"],
                "generated_at": article["meta"]["generated_at"],
            }

            # Step 3: Save to file (if requested)
            if save_to_file:
                logger.info("Step 3a: Saving article to file...")
                file_path = self._save_article(article, output_dir)
                result["file_path"] = str(file_path)
                logger.info(f"Article saved to: {file_path}")

            # Step 4: Publish to WordPress (if requested)
            if publish and self.publisher:
                logger.info("Step 3b: Publishing to WordPress...")
                publish_result = self.publisher.publish_article(article, post_config)

                if publish_result.get("success"):
                    result["wordpress"] = {
                        "post_id": publish_result["post_id"],
                        "post_url": publish_result["post_url"],
                        "status": publish_result["status"],
                    }
                    logger.info(
                        f"Published to WordPress: {publish_result['post_url']}"
                    )
                else:
                    result["wordpress_error"] = publish_result.get("error")
                    logger.error(f"WordPress publish failed: {publish_result.get('error')}")

            elif publish and not self.publisher:
                logger.warning("WordPress publisher not configured")
                result["wordpress_error"] = "Publisher not configured"

            result["success"] = True
            logger.info("Pipeline completed successfully")

        except Exception as e:
            logger.error(f"Pipeline failed: {e}", exc_info=True)
            result["error"] = str(e)

        return result

    def _fetch_github_content(
        self,
        repo_arg: str,
        extra_files: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Fetch content from a GitHub repository (public or private).

        Args:
            repo_arg: Repository in 'owner/repo' format
            extra_files: Additional file paths to fetch

        Returns:
            Search data dict compatible with ArticleGenerator
        """
        owner, repo = GitHubService.parse_repo_arg(repo_arg)
        repo_content = self.github_service.get_repo_content(
            owner=owner,
            repo=repo,
            extra_files=extra_files,
        )
        return repo_content.to_search_data()

    def _mock_search(self, query: str) -> List[Dict[str, Any]]:
        """
        Mock search results for testing.
        In actual usage, this would be replaced by WebSearch tool results.

        Args:
            query: Search query

        Returns:
            List of mock search results
        """
        logger.warning("Using mock search results. In production, use WebSearch tool.")

        return [
            {
                "title": f"Result 1 for {query}",
                "snippet": f"This is a snippet about {query}. It contains relevant information.",
                "url": "https://example.com/1",
            },
            {
                "title": f"Result 2 for {query}",
                "snippet": f"Another snippet discussing {query} in detail.",
                "url": "https://example.com/2",
            },
            {
                "title": f"Result 3 for {query}",
                "snippet": f"More information about {query} and related topics.",
                "url": "https://example.com/3",
            },
        ]

    def _save_article(
        self, article: Dict[str, Any], output_dir: str = "output"
    ) -> Path:
        """
        Save article to file.

        Args:
            article: Article dictionary
            output_dir: Output directory

        Returns:
            Path to saved file
        """
        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        title_slug = self._slugify(article["title"])
        filename = f"{timestamp}_{title_slug}.html"

        # Save article
        file_path = output_path / filename
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(article["content"])

        # Save metadata
        meta_filename = f"{timestamp}_{title_slug}_meta.json"
        meta_path = output_path / meta_filename
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(article, f, indent=2, default=str)

        return file_path

    def _slugify(self, text: str, max_length: int = 50) -> str:
        """
        Convert text to URL-friendly slug.

        Args:
            text: Text to slugify
            max_length: Maximum slug length

        Returns:
            Slugified string
        """
        import re

        # Convert to lowercase
        slug = text.lower()

        # Replace spaces with hyphens
        slug = re.sub(r"\s+", "-", slug)

        # Remove non-alphanumeric characters
        slug = re.sub(r"[^a-z0-9-]", "", slug)

        # Remove multiple consecutive hyphens
        slug = re.sub(r"-+", "-", slug)

        # Trim hyphens from ends
        slug = slug.strip("-")

        # Limit length
        if len(slug) > max_length:
            slug = slug[:max_length].rstrip("-")

        return slug or "untitled"

    def test_wordpress_connection(self) -> bool:
        """
        Test WordPress connection.

        Returns:
            True if connection successful
        """
        if not self.publisher:
            logger.error("WordPress publisher not configured")
            return False

        return self.publisher.test_connection()

    def list_templates(self) -> List[str]:
        """
        List available article templates.

        Returns:
            List of template names
        """
        return self.template_engine.list_templates()
