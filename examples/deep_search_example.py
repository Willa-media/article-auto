"""
Example: How to use Deep Search for comprehensive article research

This example demonstrates the complete deep search workflow:
1. Configure search APIs
2. Perform deep search on a topic
3. Process results for article sections
4. Use results to generate content
"""

import sys
import os
import logging
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.search.deep_search_service import (
    DeepSearchService,
    DeepSearchBatchProcessor
)
from src.search.api_implementations import create_search_providers

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def example_1_basic_deep_search():
    """Example 1: Basic deep search on a single topic"""
    print("\n" + "="*80)
    print("EXAMPLE 1: Basic Deep Search")
    print("="*80 + "\n")

    # Configure search providers
    # For this example, we'll use free options
    config = {
        'web_provider': 'duckduckgo',  # Free, no API key needed
        # Add your API keys here for better results:
        # 'brave_api_key': 'YOUR_BRAVE_API_KEY',
        # 'bing_api_key': 'YOUR_BING_API_KEY',
        # 'news_api_key': 'YOUR_NEWSAPI_KEY',
    }

    # Create search providers
    providers = create_search_providers(config)
    logger.info(f"Initialized providers: {list(providers.keys())}")

    # Create deep search service
    deep_search = DeepSearchService(providers)

    # Perform deep search
    query = "Python web development best practices"
    section_title = "Introduction to Python Web Development"
    section_context = "This section provides an overview of Python web development frameworks and modern best practices"

    print(f"Searching for: {query}")
    print(f"Section: {section_title}\n")

    results = deep_search.deep_search(
        base_query=query,
        section_title=section_title,
        section_context=section_context,
        max_queries=8,  # Generate up to 8 related queries
        max_results_per_query=5,  # Get 5 results per query
        use_iterative_deepening=False  # Set True for follow-up queries
    )

    # Display results
    print(f"\n📊 Search Results Summary:")
    print(f"   Queries used: {len(results.queries_used)}")
    print(f"   Total results: {results.total_results}")
    print(f"   Unique results: {results.unique_results}")
    print(f"   Search duration: {results.search_duration:.2f}s\n")

    print(f"🔍 Queries executed:")
    for i, query in enumerate(results.queries_used, 1):
        print(f"   {i}. {query}")

    print(f"\n📝 Top 5 Results:")
    for i, result in enumerate(results.get_top_results(5), 1):
        print(f"\n   {i}. {result.title}")
        print(f"      URL: {result.url}")
        print(f"      Score: {result.relevance_score:.3f}")
        print(f"      Source: {result.source_type} ({result.source_domain})")
        print(f"      Snippet: {result.snippet[:150]}...")

    print(f"\n💡 Key Insights:")
    for i, insight in enumerate(results.key_insights, 1):
        print(f"   {i}. {insight}")

    print(f"\n🌐 Top Sources:")
    for i, source in enumerate(results.top_sources[:5], 1):
        print(f"   {i}. {source}")

    return results


def example_2_iterative_deepening():
    """Example 2: Deep search with iterative deepening"""
    print("\n" + "="*80)
    print("EXAMPLE 2: Deep Search with Iterative Deepening")
    print("="*80 + "\n")

    config = {
        'web_provider': 'duckduckgo',
    }

    providers = create_search_providers(config)
    deep_search = DeepSearchService(providers)

    query = "artificial intelligence ethics"
    section_title = "Ethical Considerations in AI"
    section_context = "This section explores ethical challenges and frameworks for responsible AI development"

    print(f"Searching for: {query}")
    print(f"Using iterative deepening (generates follow-up queries based on initial results)\n")

    results = deep_search.deep_search(
        base_query=query,
        section_title=section_title,
        section_context=section_context,
        max_queries=6,
        max_results_per_query=5,
        use_iterative_deepening=True  # Enable follow-up queries
    )

    print(f"\n📊 Results with Iterative Deepening:")
    print(f"   Total queries: {len(results.queries_used)}")
    print(f"   Unique results: {results.unique_results}")

    print(f"\n🔍 Query progression:")
    for i, query in enumerate(results.queries_used, 1):
        marker = "📌 PRIMARY" if i == 1 else "🔄 FOLLOW-UP" if i > 6 else "📍 EXPANSION"
        print(f"   {i}. {marker}: {query}")

    # Group results by source type
    print(f"\n📚 Results by Source Type:")
    for source_type in ['web', 'academic', 'news', 'wikipedia']:
        type_results = results.get_results_by_type(source_type)
        if type_results:
            print(f"   {source_type.upper()}: {len(type_results)} results")

    return results


def example_3_multi_source_search():
    """Example 3: Deep search across multiple sources"""
    print("\n" + "="*80)
    print("EXAMPLE 3: Multi-Source Deep Search")
    print("="*80 + "\n")

    # Configure with multiple sources
    config = {
        'web_provider': 'duckduckgo',
        # Uncomment if you have API keys:
        # 'news_api_key': 'YOUR_NEWSAPI_KEY',
        # 'reddit_client_id': 'YOUR_REDDIT_CLIENT_ID',
        # 'reddit_client_secret': 'YOUR_REDDIT_CLIENT_SECRET',
        # 'reddit_user_agent': 'article-auto/1.0',
    }

    providers = create_search_providers(config)
    deep_search = DeepSearchService(providers)

    query = "climate change solutions 2025"
    section_title = "Modern Climate Change Solutions"

    print(f"Searching across multiple sources: {list(providers.keys())}\n")

    results = deep_search.deep_search(
        base_query=query,
        section_title=section_title,
        section_context="Overview of current and emerging climate solutions",
        max_queries=7,
        max_results_per_query=5,
        include_sources=['web', 'academic', 'news', 'wikipedia']  # Specify sources
    )

    print(f"\n📊 Multi-Source Results:")
    print(f"   Total unique results: {results.unique_results}")

    # Analyze source distribution
    source_counts = {}
    for result in results.results:
        source_counts[result.source_type] = source_counts.get(result.source_type, 0) + 1

    print(f"\n📈 Source Distribution:")
    for source, count in sorted(source_counts.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / results.unique_results) * 100
        print(f"   {source.upper()}: {count} results ({percentage:.1f}%)")

    # Show best result from each source type
    print(f"\n🏆 Best Result from Each Source:")
    for source_type in source_counts.keys():
        type_results = results.get_results_by_type(source_type)
        if type_results:
            best = type_results[0]
            print(f"\n   {source_type.upper()}:")
            print(f"      {best.title}")
            print(f"      Score: {best.relevance_score:.3f}")
            print(f"      URL: {best.url}")

    return results


def example_4_batch_processing():
    """Example 4: Batch process multiple article sections"""
    print("\n" + "="*80)
    print("EXAMPLE 4: Batch Processing Article Sections")
    print("="*80 + "\n")

    config = {
        'web_provider': 'duckduckgo',
    }

    providers = create_search_providers(config)
    deep_search = DeepSearchService(providers)
    batch_processor = DeepSearchBatchProcessor(deep_search)

    # Define article outline
    outline_sections = [
        {
            'title': 'Introduction to Machine Learning',
            'description': 'Overview of ML concepts and applications',
            'queries': ['machine learning basics', 'what is machine learning']
        },
        {
            'title': 'Types of Machine Learning',
            'description': 'Supervised, unsupervised, and reinforcement learning',
            'queries': ['types of machine learning', 'supervised vs unsupervised learning']
        },
        {
            'title': 'Popular ML Frameworks',
            'description': 'TensorFlow, PyTorch, scikit-learn',
            'queries': ['machine learning frameworks', 'TensorFlow vs PyTorch']
        },
        {
            'title': 'Getting Started with ML',
            'description': 'First steps in machine learning',
            'queries': ['machine learning tutorial', 'how to start machine learning']
        }
    ]

    print(f"Processing {len(outline_sections)} article sections...\n")

    # Process all sections
    section_results = batch_processor.process_article_outline(
        outline_sections=outline_sections,
        base_query="machine learning guide",
        max_results_per_section=30
    )

    # Display summary
    print(f"\n📊 Batch Processing Complete!")
    print(f"   Sections processed: {len(section_results)}")

    total_results = sum(r.unique_results for r in section_results.values())
    total_duration = sum(r.search_duration for r in section_results.values())

    print(f"   Total unique results: {total_results}")
    print(f"   Total search time: {total_duration:.2f}s")
    print(f"   Average per section: {total_duration/len(section_results):.2f}s")

    print(f"\n📝 Results per Section:")
    for section_title, results in section_results.items():
        print(f"\n   {section_title}")
        print(f"      Queries: {len(results.queries_used)}")
        print(f"      Results: {results.unique_results}")
        print(f"      Duration: {results.search_duration:.2f}s")
        print(f"      Top source: {results.top_sources[0] if results.top_sources else 'N/A'}")

    return section_results


def example_5_custom_query_expansion():
    """Example 5: Deep search with custom query expansion"""
    print("\n" + "="*80)
    print("EXAMPLE 5: Custom Query Expansion Strategies")
    print("="*80 + "\n")

    from src.search.deep_search_service import QueryExpansionService

    expander = QueryExpansionService()

    base_query = "sustainable energy"

    print(f"Base query: '{base_query}'\n")

    # Different expansion strategies based on context
    contexts = [
        ("Introduction section", "This is an introductory overview section"),
        ("How-to guide section", "This section explains how to implement solar panels"),
        ("Comparison section", "This section compares different energy sources"),
        ("Latest trends section", "This section covers latest developments in 2025")
    ]

    for context_name, context_desc in contexts:
        print(f"\n{'='*60}")
        print(f"Context: {context_name}")
        print(f"Description: {context_desc}")
        print(f"{'='*60}")

        expanded = expander.expand_query(
            base_query=base_query,
            section_context=context_desc,
            max_queries=6
        )

        print(f"\nGenerated queries:")
        for i, query in enumerate(expanded, 1):
            priority_stars = "⭐" * query.priority
            print(f"   {i}. {priority_stars} [{query.query_type}] {query.query}")


def example_6_result_filtering():
    """Example 6: Filtering and sorting deep search results"""
    print("\n" + "="*80)
    print("EXAMPLE 6: Result Filtering and Sorting")
    print("="*80 + "\n")

    config = {'web_provider': 'duckduckgo'}
    providers = create_search_providers(config)
    deep_search = DeepSearchService(providers)

    results = deep_search.deep_search(
        base_query="python programming tips",
        section_title="Python Best Practices",
        section_context="Tips and tricks for Python developers",
        max_queries=6,
        max_results_per_query=5
    )

    print(f"Total results: {results.unique_results}\n")

    # Filter by source type
    print("📚 Academic Sources:")
    academic_results = results.get_results_by_type('academic')
    for result in academic_results[:3]:
        print(f"   • {result.title} (Score: {result.relevance_score:.3f})")

    print(f"\n🌐 Web Sources:")
    web_results = results.get_results_by_type('web')
    for result in web_results[:3]:
        print(f"   • {result.title} (Score: {result.relevance_score:.3f})")

    # Get high-quality results only (score > 0.7)
    high_quality = [r for r in results.results if r.relevance_score > 0.7]
    print(f"\n⭐ High Quality Results (score > 0.7): {len(high_quality)}")
    for result in high_quality[:5]:
        print(f"   • {result.title}")
        print(f"     Score: {result.relevance_score:.3f} | {result.source_domain}")

    # Group by domain
    from collections import defaultdict
    by_domain = defaultdict(list)
    for result in results.results:
        if result.source_domain:
            by_domain[result.source_domain].append(result)

    print(f"\n🏛️ Results by Domain:")
    for domain, domain_results in sorted(by_domain.items(), key=lambda x: len(x[1]), reverse=True)[:5]:
        print(f"   {domain}: {len(domain_results)} results")


def main():
    """Run all examples"""
    print("\n" + "="*80)
    print("DEEP SEARCH EXAMPLES")
    print("Article Auto - Comprehensive Search Demonstrations")
    print("="*80)

    examples = [
        ("Basic Deep Search", example_1_basic_deep_search),
        ("Iterative Deepening", example_2_iterative_deepening),
        ("Multi-Source Search", example_3_multi_source_search),
        ("Batch Processing", example_4_batch_processing),
        ("Custom Query Expansion", example_5_custom_query_expansion),
        ("Result Filtering", example_6_result_filtering),
    ]

    print("\nAvailable examples:")
    for i, (name, _) in enumerate(examples, 1):
        print(f"   {i}. {name}")

    print("\nRunning Example 1 (Basic Deep Search)...")
    print("To run other examples, uncomment them in the main() function.\n")

    # Run example 1 by default
    example_1_basic_deep_search()

    # Uncomment to run other examples:
    # example_2_iterative_deepening()
    # example_3_multi_source_search()
    # example_4_batch_processing()
    # example_5_custom_query_expansion()
    # example_6_result_filtering()

    print("\n" + "="*80)
    print("Examples complete!")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
