"""
Main entry point for Article Auto.

This script provides a CLI interface for running the article automation pipeline.
"""

import logging
import sys
from pathlib import Path
import click
from dotenv import load_dotenv

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.workflow.pipeline import ArticlePipeline
from src.config import config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("logs/article-auto.log") if Path("logs").exists() else logging.NullHandler(),
    ],
)

logger = logging.getLogger(__name__)


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """Article Auto - Automated article generation and WordPress publishing."""
    pass


@cli.command()
@click.option(
    "--query",
    "-q",
    required=True,
    help="Search query for article content",
)
@click.option(
    "--template",
    "-t",
    default="standard-article",
    help="Template name to use (default: standard-article)",
)
@click.option(
    "--title",
    help="Article title (optional, will be generated if not provided)",
)
@click.option(
    "--publish/--no-publish",
    default=False,
    help="Publish to WordPress immediately",
)
@click.option(
    "--status",
    type=click.Choice(["draft", "publish", "pending", "private"]),
    default="draft",
    help="WordPress post status",
)
@click.option(
    "--categories",
    help="Comma-separated list of categories",
)
@click.option(
    "--tags",
    help="Comma-separated list of tags",
)
@click.option(
    "--save/--no-save",
    default=True,
    help="Save article to file",
)
@click.option(
    "--output-dir",
    default="output",
    help="Output directory for saved articles",
)
def generate(query, template, title, publish, status, categories, tags, save, output_dir):
    """Generate an article from a search query."""

    logger.info("Starting article generation...")

    try:
        # Initialize pipeline
        pipeline = ArticlePipeline()

        # Prepare article config
        article_config = {}
        if title:
            article_config["title"] = title

        # Prepare post config
        post_config = {"status": status}
        if categories:
            post_config["categories"] = [cat.strip() for cat in categories.split(",")]
        if tags:
            post_config["tags"] = [tag.strip() for tag in tags.split(",")]

        # Run pipeline
        result = pipeline.run(
            search_query=query,
            template_name=template,
            article_config=article_config,
            post_config=post_config,
            publish=publish,
            save_to_file=save,
            output_dir=output_dir,
        )

        # Display results
        if result["success"]:
            click.echo(click.style("✓ Article generated successfully!", fg="green"))
            click.echo(f"\nTitle: {result['article']['title']}")
            click.echo(f"Word Count: {result['article']['word_count']}")

            if "file_path" in result:
                click.echo(f"Saved to: {result['file_path']}")

            if "wordpress" in result:
                click.echo(f"\n✓ Published to WordPress!")
                click.echo(f"Post ID: {result['wordpress']['post_id']}")
                click.echo(f"URL: {result['wordpress']['post_url']}")
                click.echo(f"Status: {result['wordpress']['status']}")

            if "validation_warnings" in result:
                click.echo(
                    click.style(
                        f"\nWarnings: {', '.join(result['validation_warnings'])}",
                        fg="yellow",
                    )
                )

        else:
            click.echo(click.style("✗ Article generation failed!", fg="red"))
            if "error" in result:
                click.echo(f"Error: {result['error']}")
            sys.exit(1)

    except Exception as e:
        click.echo(click.style(f"✗ Error: {e}", fg="red"))
        logger.error(f"Generation failed: {e}", exc_info=True)
        sys.exit(1)


@cli.command()
def list_templates():
    """List available article templates."""
    pipeline = ArticlePipeline()
    templates = pipeline.list_templates()

    if templates:
        click.echo("Available templates:")
        for template in templates:
            click.echo(f"  - {template}")
    else:
        click.echo("No templates found in templates directory")


@cli.command()
def test_wordpress():
    """Test WordPress connection."""
    try:
        config.validate()
        pipeline = ArticlePipeline()

        if pipeline.test_wordpress_connection():
            click.echo(click.style("✓ WordPress connection successful!", fg="green"))
        else:
            click.echo(click.style("✗ WordPress connection failed!", fg="red"))
            sys.exit(1)

    except ValueError as e:
        click.echo(click.style(f"✗ Configuration error: {e}", fg="red"))
        sys.exit(1)
    except Exception as e:
        click.echo(click.style(f"✗ Connection error: {e}", fg="red"))
        sys.exit(1)


@cli.command()
def validate_config():
    """Validate configuration."""
    try:
        config.validate()
        click.echo(click.style("✓ Configuration is valid!", fg="green"))

        # Display current configuration
        click.echo("\nWordPress Settings:")
        click.echo(f"  URL: {config.wordpress_url}")
        click.echo(f"  Username: {config.wordpress_username}")
        click.echo(f"  Default Status: {config.default_post_status}")
        click.echo(f"  Default Category: {config.default_category}")

    except ValueError as e:
        click.echo(click.style(f"✗ Configuration error: {e}", fg="red"))
        click.echo("\nPlease create a .env file with the required settings.")
        click.echo("See config/.env.example for an example.")
        sys.exit(1)


if __name__ == "__main__":
    # Create logs directory if it doesn't exist
    Path("logs").mkdir(exist_ok=True)

    cli()
