"""Configuration management for Article Auto."""

import os
import yaml
from pathlib import Path
from typing import Dict, Any
from dotenv import load_dotenv


class Config:
    """Configuration manager for the application."""

    def __init__(self, config_path: str = None):
        """
        Initialize configuration.

        Args:
            config_path: Path to config.yaml file
        """
        # Load environment variables
        load_dotenv()

        # Set default paths
        self.base_dir = Path(__file__).parent.parent
        self.config_path = config_path or self.base_dir / "config" / "config.yaml"

        # Load YAML configuration
        self.config_data = self._load_yaml_config()

        # WordPress settings
        self.wordpress_url = os.getenv("WORDPRESS_URL")
        self.wordpress_username = os.getenv("WORDPRESS_USERNAME")
        self.wordpress_password = os.getenv("WORDPRESS_PASSWORD")

        # Article settings
        self.default_template = os.getenv("DEFAULT_TEMPLATE", "standard-article")
        self.min_word_count = int(os.getenv("MIN_WORD_COUNT", "500"))
        self.max_search_results = int(os.getenv("MAX_SEARCH_RESULTS", "10"))

        # WordPress post settings
        self.default_post_status = os.getenv("DEFAULT_POST_STATUS", "draft")
        self.default_category = os.getenv("DEFAULT_CATEGORY", "Articles")
        self.default_author_id = int(os.getenv("DEFAULT_AUTHOR_ID", "1"))

        # GitHub settings (for private repo access)
        self.github_token = os.getenv("GITHUB_TOKEN")

    def _load_yaml_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        if not self.config_path.exists():
            return {}

        with open(self.config_path, 'r') as f:
            return yaml.safe_load(f) or {}

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by key.

        Args:
            key: Configuration key (supports nested keys with dot notation)
            default: Default value if key not found

        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self.config_data

        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default

        return value if value is not None else default

    def validate(self) -> bool:
        """
        Validate required configuration.

        Returns:
            True if configuration is valid

        Raises:
            ValueError: If required configuration is missing
        """
        required_fields = [
            ("wordpress_url", self.wordpress_url),
            ("wordpress_username", self.wordpress_username),
            ("wordpress_password", self.wordpress_password),
        ]

        missing = [field for field, value in required_fields if not value]

        if missing:
            raise ValueError(
                f"Missing required configuration: {', '.join(missing)}. "
                f"Please check your .env file."
            )

        return True


# Global configuration instance
config = Config()
