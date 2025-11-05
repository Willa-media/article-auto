"""WordPress publisher for publishing articles to WordPress."""

from typing import Dict, Any, List, Optional
import logging
from datetime import datetime
from wordpress_xmlrpc import Client, WordPressPost
from wordpress_xmlrpc.methods.posts import NewPost, EditPost, GetPost
from wordpress_xmlrpc.methods.taxonomies import GetTerms
from wordpress_xmlrpc.compat import xmlrpc_client

logger = logging.getLogger(__name__)


class WordPressPublisher:
    """Publisher for WordPress sites."""

    def __init__(
        self,
        url: str,
        username: str,
        password: str,
        default_status: str = "draft",
        default_category: str = "Articles",
    ):
        """
        Initialize WordPress publisher.

        Args:
            url: WordPress site URL
            username: WordPress username
            password: WordPress application password
            default_status: Default post status (draft, publish, pending, private)
            default_category: Default category name
        """
        self.url = url
        self.username = username
        self.default_status = default_status
        self.default_category = default_category

        # Construct XML-RPC endpoint
        xmlrpc_url = f"{url.rstrip('/')}/xmlrpc.php"

        try:
            self.client = Client(xmlrpc_url, username, password)
            logger.info(f"Connected to WordPress at {url}")
        except Exception as e:
            logger.error(f"Failed to connect to WordPress: {e}")
            raise

    def publish_article(
        self,
        article: Dict[str, Any],
        post_config: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Publish an article to WordPress.

        Args:
            article: Article dictionary with title, content, excerpt
            post_config: Additional post configuration (status, categories, tags)

        Returns:
            Dictionary with post ID and URL
        """
        logger.info(f"Publishing article: {article.get('title', 'Untitled')}")

        # Create post object
        post = WordPressPost()

        # Set basic fields
        post.title = article.get("title", "Untitled Article")
        post.content = article.get("content", "")
        post.excerpt = article.get("excerpt", "")

        # Set post status
        config = post_config or {}
        post.post_status = config.get("status", self.default_status)

        # Set post date
        if "date" in config:
            if isinstance(config["date"], str):
                post.date = datetime.fromisoformat(config["date"])
            else:
                post.date = config["date"]

        # Set categories
        categories = config.get("categories", [self.default_category])
        post.terms_names = {"category": categories}

        # Set tags
        if "tags" in config and config["tags"]:
            post.terms_names["post_tag"] = config["tags"]

        # Set custom fields
        if "custom_fields" in config:
            post.custom_fields = config["custom_fields"]

        # Set featured image
        if "featured_image_id" in config:
            post.thumbnail = config["featured_image_id"]

        try:
            # Publish post
            post_id = self.client.call(NewPost(post))
            post_url = f"{self.url}/?p={post_id}"

            logger.info(f"Article published successfully. Post ID: {post_id}")

            return {
                "success": True,
                "post_id": post_id,
                "post_url": post_url,
                "status": post.post_status,
            }

        except Exception as e:
            logger.error(f"Failed to publish article: {e}")
            return {
                "success": False,
                "error": str(e),
            }

    def update_article(
        self,
        post_id: int,
        article: Dict[str, Any],
        post_config: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Update an existing WordPress post.

        Args:
            post_id: ID of the post to update
            article: Article dictionary with updated content
            post_config: Additional post configuration

        Returns:
            Dictionary with update status
        """
        logger.info(f"Updating post ID: {post_id}")

        try:
            # Get existing post
            post = self.client.call(GetPost(post_id))

            # Update fields
            post.title = article.get("title", post.title)
            post.content = article.get("content", post.content)
            post.excerpt = article.get("excerpt", post.excerpt)

            # Update configuration
            if post_config:
                if "status" in post_config:
                    post.post_status = post_config["status"]
                if "categories" in post_config:
                    post.terms_names = {"category": post_config["categories"]}
                if "tags" in post_config:
                    post.terms_names["post_tag"] = post_config["tags"]

            # Update post
            self.client.call(EditPost(post_id, post))

            logger.info(f"Post {post_id} updated successfully")

            return {
                "success": True,
                "post_id": post_id,
                "message": "Post updated successfully",
            }

        except Exception as e:
            logger.error(f"Failed to update post {post_id}: {e}")
            return {
                "success": False,
                "error": str(e),
            }

    def get_categories(self) -> List[Dict[str, Any]]:
        """
        Get all categories from WordPress.

        Returns:
            List of category dictionaries
        """
        try:
            categories = self.client.call(GetTerms("category"))
            return [
                {"id": cat.id, "name": cat.name, "slug": cat.slug}
                for cat in categories
            ]
        except Exception as e:
            logger.error(f"Failed to get categories: {e}")
            return []

    def get_tags(self) -> List[Dict[str, Any]]:
        """
        Get all tags from WordPress.

        Returns:
            List of tag dictionaries
        """
        try:
            tags = self.client.call(GetTerms("post_tag"))
            return [
                {"id": tag.id, "name": tag.name, "slug": tag.slug}
                for tag in tags
            ]
        except Exception as e:
            logger.error(f"Failed to get tags: {e}")
            return []

    def test_connection(self) -> bool:
        """
        Test connection to WordPress.

        Returns:
            True if connection is successful
        """
        try:
            # Try to get categories as a connection test
            self.client.call(GetTerms("category"))
            logger.info("WordPress connection test successful")
            return True
        except Exception as e:
            logger.error(f"WordPress connection test failed: {e}")
            return False

    def publish_draft(
        self,
        article: Dict[str, Any],
        categories: Optional[List[str]] = None,
        tags: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Convenience method to publish article as draft.

        Args:
            article: Article dictionary
            categories: List of category names
            tags: List of tag names

        Returns:
            Dictionary with post ID and URL
        """
        post_config = {
            "status": "draft",
            "categories": categories or [self.default_category],
            "tags": tags or [],
        }
        return self.publish_article(article, post_config)

    def publish_immediately(
        self,
        article: Dict[str, Any],
        categories: Optional[List[str]] = None,
        tags: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Convenience method to publish article immediately.

        Args:
            article: Article dictionary
            categories: List of category names
            tags: List of tag names

        Returns:
            Dictionary with post ID and URL
        """
        post_config = {
            "status": "publish",
            "categories": categories or [self.default_category],
            "tags": tags or [],
        }
        return self.publish_article(article, post_config)
