"""
Example usage of Article Auto programmatically.

This script demonstrates how to use the Article Auto pipeline
programmatically instead of via CLI.
"""

import logging
from pathlib import Path
from dotenv import load_dotenv

# Setup
load_dotenv()
logging.basicConfig(level=logging.INFO)

from src.workflow.pipeline import ArticlePipeline
from src.search import SearchService


def example_basic_usage():
    """Basic example: generate and save article locally."""

    print("=" * 60)
    print("Example 1: Basic Usage - Generate and Save Locally")
    print("=" * 60)

    # Initialize pipeline
    pipeline = ArticlePipeline()

    # Run pipeline
    result = pipeline.run(
        search_query="Python programming best practices",
        template_name="standard-article",
        article_config={
            "title": "Python Best Practices for Clean Code",
            "author": "Article Auto",
            "excerpt": "Learn the essential best practices for writing clean Python code.",
        },
        publish=False,  # Don't publish, just save locally
        save_to_file=True,
        output_dir="output",
    )

    # Check results
    if result["success"]:
        print(f"✓ Article generated successfully!")
        print(f"  Title: {result['article']['title']}")
        print(f"  Word Count: {result['article']['word_count']}")
        print(f"  Saved to: {result['file_path']}")
    else:
        print(f"✗ Failed: {result.get('error')}")


def example_publish_to_wordpress():
    """Example: generate and publish to WordPress."""

    print("\n" + "=" * 60)
    print("Example 2: Generate and Publish to WordPress")
    print("=" * 60)

    # Initialize pipeline (will use credentials from .env)
    pipeline = ArticlePipeline()

    # Configure article
    article_config = {
        "title": "Getting Started with Machine Learning",
        "author": "Tech Writer",
        "excerpt": "A comprehensive guide to starting your machine learning journey.",
    }

    # Configure WordPress post
    post_config = {
        "status": "draft",  # or "publish"
        "categories": ["Technology", "AI"],
        "tags": ["machine-learning", "ai", "tutorial"],
    }

    # Run pipeline with publishing
    result = pipeline.run(
        search_query="machine learning for beginners",
        template_name="how-to-guide",
        article_config=article_config,
        post_config=post_config,
        publish=True,  # Publish to WordPress
        save_to_file=True,  # Also save locally
    )

    # Check results
    if result["success"]:
        print(f"✓ Article generated and published!")
        print(f"  Title: {result['article']['title']}")
        print(f"  Word Count: {result['article']['word_count']}")

        if "wordpress" in result:
            print(f"\n  WordPress:")
            print(f"    Post ID: {result['wordpress']['post_id']}")
            print(f"    URL: {result['wordpress']['post_url']}")
            print(f"    Status: {result['wordpress']['status']}")

        if "file_path" in result:
            print(f"\n  Local Copy: {result['file_path']}")
    else:
        print(f"✗ Failed: {result.get('error')}")
        if "wordpress_error" in result:
            print(f"  WordPress Error: {result['wordpress_error']}")


def example_multiple_articles():
    """Example: generate multiple articles in batch."""

    print("\n" + "=" * 60)
    print("Example 3: Batch Generate Multiple Articles")
    print("=" * 60)

    pipeline = ArticlePipeline()

    # Define multiple article topics
    topics = [
        {
            "query": "JavaScript async await patterns",
            "title": "Mastering Async/Await in JavaScript",
            "template": "standard-article",
            "categories": ["Programming", "JavaScript"],
        },
        {
            "query": "Docker container best practices",
            "title": "Docker Best Practices: A Complete Guide",
            "template": "listicle",
            "categories": ["DevOps", "Docker"],
        },
        {
            "query": "Git workflow strategies",
            "title": "How to Set Up a Git Workflow",
            "template": "how-to-guide",
            "categories": ["Development", "Git"],
        },
    ]

    results = []

    for topic in topics:
        print(f"\nGenerating: {topic['title']}...")

        result = pipeline.run(
            search_query=topic["query"],
            template_name=topic["template"],
            article_config={"title": topic["title"]},
            post_config={
                "status": "draft",
                "categories": topic["categories"],
            },
            publish=False,  # Set to True to publish all
            save_to_file=True,
        )

        results.append(result)

        if result["success"]:
            print(f"  ✓ Done: {result['article']['word_count']} words")
        else:
            print(f"  ✗ Failed: {result.get('error')}")

    # Summary
    print(f"\n{'-' * 60}")
    print(f"Generated {sum(1 for r in results if r['success'])} / {len(topics)} articles")


def example_custom_template_variables():
    """Example: using custom template variables."""

    print("\n" + "=" * 60)
    print("Example 4: Custom Template Variables")
    print("=" * 60)

    pipeline = ArticlePipeline()

    # Custom variables that will be available in the template
    article_config = {
        "title": "Web Development Tips",
        "author": "John Doe",
        "excerpt": "Essential tips for modern web development",
        # Custom variables
        "custom_content": """
            <h3>Additional Tips</h3>
            <p>Here are some extra insights that weren't covered above.</p>
        """,
        "requirements": [
            "Basic HTML/CSS knowledge",
            "Understanding of JavaScript",
            "A code editor",
        ],
        "tips": [
            "Always validate your HTML",
            "Use semantic HTML elements",
            "Optimize images for web",
            "Test across multiple browsers",
        ],
        "conclusion_text": "By following these tips, you'll be well on your way to becoming a better web developer.",
    }

    result = pipeline.run(
        search_query="web development tips 2024",
        template_name="how-to-guide",
        article_config=article_config,
        publish=False,
        save_to_file=True,
    )

    if result["success"]:
        print(f"✓ Article with custom variables generated!")
        print(f"  Check {result['file_path']} to see how custom variables are used")


def example_test_connection():
    """Example: test WordPress connection."""

    print("\n" + "=" * 60)
    print("Example 5: Test WordPress Connection")
    print("=" * 60)

    pipeline = ArticlePipeline()

    if pipeline.test_wordpress_connection():
        print("✓ WordPress connection successful!")

        # Get available categories
        categories = pipeline.publisher.get_categories()
        print(f"\nAvailable categories ({len(categories)}):")
        for cat in categories[:5]:
            print(f"  - {cat['name']}")

        # Get available tags
        tags = pipeline.publisher.get_tags()
        print(f"\nAvailable tags ({len(tags)}):")
        for tag in tags[:5]:
            print(f"  - {tag['name']}")
    else:
        print("✗ WordPress connection failed!")
        print("  Check your .env configuration")


def example_with_search_service():
    """Example: using search service directly."""

    print("\n" + "=" * 60)
    print("Example 6: Using Search Service Directly")
    print("=" * 60)

    # Initialize search service
    search_service = SearchService(max_results=10)

    # In real usage with Claude Code, you'd get this from WebSearch tool
    # For now, we'll use mock data
    mock_search_data = [
        {
            "title": "React Hooks Guide",
            "snippet": "Learn how to use React Hooks effectively in your applications...",
            "url": "https://example.com/react-hooks",
        },
        {
            "title": "Advanced React Patterns",
            "snippet": "Explore advanced patterns and techniques for React development...",
            "url": "https://example.com/advanced-react",
        },
    ]

    # Parse search results
    parsed = search_service.parse_search_results(mock_search_data)
    print(f"Parsed {len(parsed)} search results")

    # Extract key information
    info = search_service.extract_key_information(parsed)
    print(f"\nExtracted information:")
    print(f"  Total results: {info['total_results']}")
    print(f"  Summary length: {len(info['summary'])} characters")
    print(f"  Sources: {len(info['sources'])}")

    # Format sources for article
    sources_html = search_service.format_sources_list(parsed)
    print(f"\nFormatted sources HTML:\n{sources_html}")


if __name__ == "__main__":
    # Create necessary directories
    Path("logs").mkdir(exist_ok=True)
    Path("output").mkdir(exist_ok=True)

    # Run examples
    print("\n🚀 Article Auto - Example Usage\n")

    # Uncomment the examples you want to run:

    example_basic_usage()
    # example_publish_to_wordpress()  # Requires WordPress credentials
    # example_multiple_articles()
    # example_custom_template_variables()
    # example_test_connection()  # Requires WordPress credentials
    example_with_search_service()

    print("\n" + "=" * 60)
    print("Examples completed!")
    print("=" * 60)
