"""
Deep Search Service - Multi-layered search with query expansion and result aggregation
"""

import hashlib
import logging
from dataclasses import dataclass, field
from typing import List, Dict, Set, Optional, Tuple
from datetime import datetime
from collections import defaultdict
import time

logger = logging.getLogger(__name__)


@dataclass
class DeepSearchQuery:
    """Represents a search query with metadata"""
    query: str
    query_type: str  # primary, variation, related, specific, comparison
    priority: int  # 1-5, higher = more important
    section_context: str = ""


@dataclass
class SearchResultItem:
    """Unified search result from any source"""
    title: str
    snippet: str
    url: str
    source_type: str  # web, news, academic, wikipedia, reddit
    relevance_score: float = 0.0
    published_date: Optional[datetime] = None
    author: Optional[str] = None
    source_domain: Optional[str] = None
    key_facts: List[str] = field(default_factory=list)

    def get_content_hash(self) -> str:
        """Generate unique hash for deduplication"""
        content = f"{self.title.lower()}{self.snippet.lower()}"
        return hashlib.md5(content.encode()).hexdigest()


@dataclass
class DeepSearchResults:
    """Aggregated results from deep search"""
    section_title: str
    queries_used: List[str]
    total_results: int
    unique_results: int
    results: List[SearchResultItem]
    key_insights: List[str] = field(default_factory=list)
    top_sources: List[str] = field(default_factory=list)
    search_duration: float = 0.0

    def get_top_results(self, n: int = 10) -> List[SearchResultItem]:
        """Get top N results by relevance score"""
        sorted_results = sorted(self.results, key=lambda x: x.relevance_score, reverse=True)
        return sorted_results[:n]

    def get_results_by_type(self, source_type: str) -> List[SearchResultItem]:
        """Filter results by source type"""
        return [r for r in self.results if r.source_type == source_type]


class QueryExpansionService:
    """Generate multiple targeted queries for deep search"""

    def __init__(self):
        self.expansion_patterns = {
            'definition': ['{topic} definition', 'what is {topic}', '{topic} meaning'],
            'howto': ['how to {topic}', '{topic} tutorial', '{topic} guide', '{topic} step by step'],
            'benefits': ['{topic} benefits', '{topic} advantages', 'why {topic}', '{topic} pros'],
            'challenges': ['{topic} challenges', '{topic} problems', '{topic} cons', '{topic} disadvantages'],
            'comparison': ['{topic} vs', '{topic} alternatives', '{topic} comparison', 'best {topic}'],
            'examples': ['{topic} examples', '{topic} use cases', '{topic} applications'],
            'statistics': ['{topic} statistics', '{topic} data', '{topic} trends', '{topic} research'],
            'best_practices': ['{topic} best practices', '{topic} tips', '{topic} techniques'],
            'latest': ['latest {topic}', '{topic} 2025', 'new {topic}', '{topic} trends'],
            'expert': ['{topic} expert opinion', '{topic} analysis', '{topic} review']
        }

    def expand_query(
        self,
        base_query: str,
        section_context: str,
        expansion_types: List[str] = None,
        max_queries: int = 10
    ) -> List[DeepSearchQuery]:
        """
        Generate multiple targeted queries for deep search

        Args:
            base_query: The main search topic
            section_context: Context about what section this is for
            expansion_types: Which types of expansions to use (default: all)
            max_queries: Maximum number of queries to generate

        Returns:
            List of DeepSearchQuery objects
        """
        queries = []

        # Primary query (highest priority)
        queries.append(DeepSearchQuery(
            query=base_query,
            query_type='primary',
            priority=5,
            section_context=section_context
        ))

        # Determine which expansion types to use
        if expansion_types is None:
            expansion_types = self._auto_detect_expansion_types(section_context)

        # Generate expansions
        for exp_type in expansion_types:
            if exp_type in self.expansion_patterns:
                patterns = self.expansion_patterns[exp_type]
                for pattern in patterns[:2]:  # Limit to 2 per type
                    query = pattern.format(topic=base_query)
                    priority = self._calculate_priority(exp_type, section_context)

                    queries.append(DeepSearchQuery(
                        query=query,
                        query_type=exp_type,
                        priority=priority,
                        section_context=section_context
                    ))

                    if len(queries) >= max_queries:
                        break

            if len(queries) >= max_queries:
                break

        # Sort by priority (highest first)
        queries.sort(key=lambda x: x.priority, reverse=True)

        return queries[:max_queries]

    def _auto_detect_expansion_types(self, section_context: str) -> List[str]:
        """Automatically determine which expansion types to use based on context"""
        context_lower = section_context.lower()
        expansion_types = []

        # Pattern matching for context
        if any(word in context_lower for word in ['introduction', 'overview', 'what is']):
            expansion_types.extend(['definition', 'benefits', 'examples'])
        elif any(word in context_lower for word in ['how to', 'guide', 'tutorial', 'steps']):
            expansion_types.extend(['howto', 'best_practices', 'examples'])
        elif any(word in context_lower for word in ['benefits', 'advantages', 'pros']):
            expansion_types.extend(['benefits', 'examples', 'statistics'])
        elif any(word in context_lower for word in ['challenges', 'problems', 'cons']):
            expansion_types.extend(['challenges', 'comparison'])
        elif any(word in context_lower for word in ['comparison', 'vs', 'alternatives']):
            expansion_types.extend(['comparison', 'best_practices'])
        elif any(word in context_lower for word in ['latest', 'trends', 'future', '2025']):
            expansion_types.extend(['latest', 'expert', 'statistics'])
        else:
            # Default mix
            expansion_types = ['definition', 'howto', 'benefits', 'examples', 'best_practices']

        return expansion_types

    def _calculate_priority(self, expansion_type: str, section_context: str) -> int:
        """Calculate priority score (1-5) based on expansion type and context"""
        # Base priorities
        priority_map = {
            'definition': 4,
            'howto': 4,
            'benefits': 3,
            'examples': 3,
            'best_practices': 3,
            'statistics': 3,
            'challenges': 2,
            'comparison': 2,
            'latest': 2,
            'expert': 2
        }

        base_priority = priority_map.get(expansion_type, 2)

        # Boost priority if expansion type matches context
        context_lower = section_context.lower()
        if expansion_type in context_lower:
            base_priority = min(5, base_priority + 1)

        return base_priority

    def generate_follow_up_queries(
        self,
        original_query: str,
        initial_results: List[SearchResultItem],
        max_queries: int = 5
    ) -> List[DeepSearchQuery]:
        """
        Generate follow-up queries based on initial search results
        This is for iterative deepening
        """
        follow_up_queries = []

        # Extract common terms from top results
        common_terms = self._extract_common_terms(initial_results[:5])

        # Generate queries combining original with common terms
        for term in common_terms[:max_queries]:
            query = f"{original_query} {term}"
            follow_up_queries.append(DeepSearchQuery(
                query=query,
                query_type='followup',
                priority=3,
                section_context=f"Follow-up based on: {term}"
            ))

        return follow_up_queries

    def _extract_common_terms(self, results: List[SearchResultItem]) -> List[str]:
        """Extract frequently occurring terms from search results"""
        # Simple implementation - count word frequency in titles/snippets
        word_freq = defaultdict(int)
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'from', 'is', 'are', 'was', 'were'}

        for result in results:
            text = f"{result.title} {result.snippet}".lower()
            words = text.split()
            for word in words:
                word = word.strip('.,;:!?()[]{}')
                if len(word) > 3 and word not in stop_words:
                    word_freq[word] += 1

        # Return top terms
        sorted_terms = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [term for term, freq in sorted_terms[:10] if freq >= 2]


class ResultAggregator:
    """Aggregate and deduplicate search results from multiple sources"""

    def __init__(self):
        self.domain_authority_scores = self._load_domain_authority()

    def _load_domain_authority(self) -> Dict[str, float]:
        """Load domain authority scores for common domains"""
        # Simplified domain authority scores (0.0 - 1.0)
        return {
            # High authority domains
            'wikipedia.org': 0.95,
            'nature.com': 0.95,
            'science.org': 0.95,
            'ieee.org': 0.95,
            'nih.gov': 0.95,
            'edu': 0.90,  # Any .edu domain
            'gov': 0.90,  # Any .gov domain
            'nytimes.com': 0.90,
            'wsj.com': 0.90,
            'bbc.com': 0.90,
            'reuters.com': 0.90,
            'theguardian.com': 0.85,
            'forbes.com': 0.85,
            'techcrunch.com': 0.80,
            'wired.com': 0.80,
            'medium.com': 0.70,
            'stackoverflow.com': 0.85,
            'github.com': 0.85,
            # Default for others
            'default': 0.50
        }

    def aggregate_results(
        self,
        results_by_source: Dict[str, List[SearchResultItem]],
        dedup: bool = True
    ) -> List[SearchResultItem]:
        """
        Aggregate results from multiple sources

        Args:
            results_by_source: Dict mapping source name to results
            dedup: Whether to deduplicate results

        Returns:
            Aggregated list of SearchResultItem
        """
        all_results = []

        # Flatten all results
        for source, results in results_by_source.items():
            all_results.extend(results)

        logger.info(f"Total results before deduplication: {len(all_results)}")

        # Deduplicate if requested
        if dedup:
            all_results = self._deduplicate_results(all_results)
            logger.info(f"Results after deduplication: {len(all_results)}")

        # Calculate relevance scores
        all_results = self._calculate_relevance_scores(all_results)

        return all_results

    def _deduplicate_results(self, results: List[SearchResultItem]) -> List[SearchResultItem]:
        """Remove duplicate results based on content hash and URL"""
        seen_hashes = set()
        seen_urls = set()
        unique_results = []

        for result in results:
            content_hash = result.get_content_hash()

            # Skip if we've seen this content or URL
            if content_hash in seen_hashes or result.url in seen_urls:
                continue

            seen_hashes.add(content_hash)
            seen_urls.add(result.url)
            unique_results.append(result)

        return unique_results

    def _calculate_relevance_scores(self, results: List[SearchResultItem]) -> List[SearchResultItem]:
        """Calculate relevance scores for results"""
        for result in results:
            score = 0.0

            # Base score by source type
            source_type_scores = {
                'academic': 0.30,
                'news': 0.25,
                'web': 0.20,
                'wikipedia': 0.30,
                'reddit': 0.15
            }
            score += source_type_scores.get(result.source_type, 0.20)

            # Domain authority
            domain_score = self._get_domain_authority(result.source_domain or result.url)
            score += domain_score * 0.40

            # Recency (if available)
            if result.published_date:
                recency_score = self._calculate_recency_score(result.published_date)
                score += recency_score * 0.10

            # Title length (prefer descriptive titles)
            if result.title:
                title_score = min(len(result.title) / 100, 0.10)
                score += title_score

            # Snippet quality (longer, more detailed snippets)
            if result.snippet:
                snippet_score = min(len(result.snippet) / 500, 0.10)
                score += snippet_score

            result.relevance_score = min(score, 1.0)

        return results

    def _get_domain_authority(self, url: str) -> float:
        """Get domain authority score for a URL"""
        if not url:
            return self.domain_authority_scores['default']

        # Extract domain
        domain = url.replace('https://', '').replace('http://', '').split('/')[0]
        domain = domain.replace('www.', '')

        # Check for exact match
        if domain in self.domain_authority_scores:
            return self.domain_authority_scores[domain]

        # Check for .edu or .gov
        if domain.endswith('.edu'):
            return self.domain_authority_scores['edu']
        if domain.endswith('.gov'):
            return self.domain_authority_scores['gov']

        # Check for partial matches
        for key, score in self.domain_authority_scores.items():
            if key in domain:
                return score

        return self.domain_authority_scores['default']

    def _calculate_recency_score(self, published_date: datetime) -> float:
        """Calculate score based on how recent the content is"""
        if not published_date:
            return 0.5

        days_old = (datetime.now() - published_date).days

        # Score decreases with age
        if days_old < 30:
            return 1.0
        elif days_old < 90:
            return 0.9
        elif days_old < 180:
            return 0.8
        elif days_old < 365:
            return 0.7
        elif days_old < 730:
            return 0.6
        else:
            return 0.5


class DeepSearchService:
    """
    Deep search service that performs multi-layered search with query expansion
    """

    def __init__(self, search_providers: Dict):
        """
        Initialize with search providers

        Args:
            search_providers: Dict of search service instances
                {
                    'web': WebSearchService,
                    'news': NewsSearchService,
                    'academic': AcademicSearchService,
                    'wikipedia': WikipediaSearchService,
                    'reddit': RedditSearchService
                }
        """
        self.search_providers = search_providers
        self.query_expander = QueryExpansionService()
        self.aggregator = ResultAggregator()

    def deep_search(
        self,
        base_query: str,
        section_title: str,
        section_context: str = "",
        max_queries: int = 10,
        max_results_per_query: int = 5,
        use_iterative_deepening: bool = False,
        include_sources: List[str] = None
    ) -> DeepSearchResults:
        """
        Perform deep search with query expansion and multi-source aggregation

        Args:
            base_query: The main search query
            section_title: Title of the article section this is for
            section_context: Additional context about the section
            max_queries: Maximum number of expanded queries to use
            max_results_per_query: Max results to fetch per query
            use_iterative_deepening: Whether to generate follow-up queries
            include_sources: Which sources to search (default: all)

        Returns:
            DeepSearchResults object with aggregated results
        """
        start_time = time.time()

        logger.info(f"Starting deep search for: {base_query}")
        logger.info(f"Section: {section_title}")

        # Step 1: Expand queries
        expanded_queries = self.query_expander.expand_query(
            base_query=base_query,
            section_context=section_context or section_title,
            max_queries=max_queries
        )

        logger.info(f"Generated {len(expanded_queries)} expanded queries")

        # Step 2: Execute searches across all sources
        all_results = {}
        queries_used = []

        for deep_query in expanded_queries:
            queries_used.append(deep_query.query)

            # Search each source
            query_results = self._search_all_sources(
                deep_query.query,
                max_results_per_query,
                include_sources
            )

            # Aggregate results by source
            for source, results in query_results.items():
                if source not in all_results:
                    all_results[source] = []
                all_results[source].extend(results)

        # Step 3: Aggregate and deduplicate
        aggregated_results = self.aggregator.aggregate_results(
            all_results,
            dedup=True
        )

        logger.info(f"Aggregated to {len(aggregated_results)} unique results")

        # Step 4: Iterative deepening (optional)
        if use_iterative_deepening and aggregated_results:
            follow_up_queries = self.query_expander.generate_follow_up_queries(
                base_query,
                aggregated_results,
                max_queries=3
            )

            logger.info(f"Generated {len(follow_up_queries)} follow-up queries")

            for deep_query in follow_up_queries:
                queries_used.append(deep_query.query)
                query_results = self._search_all_sources(
                    deep_query.query,
                    max_results_per_query,
                    include_sources
                )

                for source, results in query_results.items():
                    if source not in all_results:
                        all_results[source] = []
                    all_results[source].extend(results)

            # Re-aggregate with new results
            aggregated_results = self.aggregator.aggregate_results(
                all_results,
                dedup=True
            )

        # Step 5: Extract key insights
        key_insights = self._extract_key_insights(aggregated_results[:20])

        # Step 6: Identify top sources
        top_sources = self._identify_top_sources(aggregated_results[:20])

        duration = time.time() - start_time

        # Create results object
        results = DeepSearchResults(
            section_title=section_title,
            queries_used=queries_used,
            total_results=sum(len(v) for v in all_results.values()),
            unique_results=len(aggregated_results),
            results=aggregated_results,
            key_insights=key_insights,
            top_sources=top_sources,
            search_duration=duration
        )

        logger.info(f"Deep search completed in {duration:.2f}s")
        logger.info(f"Total: {results.total_results}, Unique: {results.unique_results}")

        return results

    def _search_all_sources(
        self,
        query: str,
        max_results: int,
        include_sources: List[str] = None
    ) -> Dict[str, List[SearchResultItem]]:
        """Execute search across all available sources"""
        results = {}

        if include_sources is None:
            include_sources = list(self.search_providers.keys())

        for source_name, provider in self.search_providers.items():
            if source_name not in include_sources:
                continue

            try:
                source_results = self._search_single_source(
                    provider,
                    source_name,
                    query,
                    max_results
                )
                if source_results:
                    results[source_name] = source_results
                    logger.debug(f"{source_name}: {len(source_results)} results")
            except Exception as e:
                logger.warning(f"Error searching {source_name}: {str(e)}")
                continue

        return results

    def _search_single_source(
        self,
        provider,
        source_name: str,
        query: str,
        max_results: int
    ) -> List[SearchResultItem]:
        """
        Search a single source and convert to standardized format
        """
        results = []

        # Call the appropriate search method based on source
        if source_name == 'web':
            raw_results = provider.search(query, count=max_results)
        elif source_name == 'news':
            raw_results = provider.search_everything(query, days_back=30)[:max_results]
        elif source_name == 'academic':
            raw_results = provider.search_papers(query, limit=max_results)
        elif source_name == 'wikipedia':
            # Wikipedia returns titles, need to get summaries
            titles = provider.search(query, results=max_results)
            raw_results = []
            for title in titles:
                try:
                    summary = provider.get_summary(title, sentences=2)
                    raw_results.append({
                        'title': title,
                        'snippet': summary,
                        'url': f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}"
                    })
                except:
                    continue
        elif source_name == 'reddit':
            raw_results = provider.search_posts(query, limit=max_results)
        else:
            return results

        # Convert to SearchResultItem
        for item in raw_results:
            try:
                result = self._convert_to_search_result(item, source_name)
                if result:
                    results.append(result)
            except Exception as e:
                logger.warning(f"Error converting result: {str(e)}")
                continue

        return results

    def _convert_to_search_result(self, raw_item: Dict, source_type: str) -> Optional[SearchResultItem]:
        """Convert raw search result to SearchResultItem"""
        try:
            # Extract common fields based on source type
            if source_type == 'web':
                return SearchResultItem(
                    title=raw_item.get('title', ''),
                    snippet=raw_item.get('snippet', ''),
                    url=raw_item.get('url', ''),
                    source_type='web',
                    source_domain=self._extract_domain(raw_item.get('url', ''))
                )
            elif source_type == 'news':
                return SearchResultItem(
                    title=raw_item.get('title', ''),
                    snippet=raw_item.get('description', ''),
                    url=raw_item.get('url', ''),
                    source_type='news',
                    author=raw_item.get('author'),
                    published_date=self._parse_date(raw_item.get('publishedAt')),
                    source_domain=raw_item.get('source', {}).get('name')
                )
            elif source_type == 'academic':
                return SearchResultItem(
                    title=raw_item.get('title', ''),
                    snippet=raw_item.get('abstract', '')[:500],
                    url=raw_item.get('url', ''),
                    source_type='academic',
                    author=', '.join([a.get('name', '') for a in raw_item.get('authors', [])[:3]]),
                    published_date=self._parse_year(raw_item.get('year')),
                    source_domain='academic'
                )
            elif source_type == 'wikipedia':
                return SearchResultItem(
                    title=raw_item.get('title', ''),
                    snippet=raw_item.get('snippet', ''),
                    url=raw_item.get('url', ''),
                    source_type='wikipedia',
                    source_domain='wikipedia.org'
                )
            elif source_type == 'reddit':
                return SearchResultItem(
                    title=raw_item.get('title', ''),
                    snippet=raw_item.get('selftext', '')[:500],
                    url=raw_item.get('url', ''),
                    source_type='reddit',
                    source_domain='reddit.com'
                )
        except Exception as e:
            logger.warning(f"Error converting item: {str(e)}")
            return None

    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL"""
        try:
            domain = url.replace('https://', '').replace('http://', '').split('/')[0]
            return domain.replace('www.', '')
        except:
            return ''

    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """Parse date string to datetime"""
        if not date_str:
            return None
        try:
            return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        except:
            return None

    def _parse_year(self, year: int) -> Optional[datetime]:
        """Convert year to datetime"""
        if not year:
            return None
        try:
            return datetime(year, 1, 1)
        except:
            return None

    def _extract_key_insights(self, results: List[SearchResultItem]) -> List[str]:
        """Extract key insights from top results"""
        insights = []

        # Simple approach: extract first sentence from top snippets
        for result in results[:10]:
            if result.snippet:
                # Get first sentence
                sentences = result.snippet.split('. ')
                if sentences:
                    insight = sentences[0].strip()
                    if len(insight) > 30 and insight not in insights:
                        insights.append(insight)

        return insights[:5]

    def _identify_top_sources(self, results: List[SearchResultItem]) -> List[str]:
        """Identify top authoritative sources from results"""
        sources = []
        seen_domains = set()

        for result in results:
            if result.source_domain and result.source_domain not in seen_domains:
                sources.append(result.source_domain)
                seen_domains.add(result.source_domain)

                if len(sources) >= 10:
                    break

        return sources


class DeepSearchBatchProcessor:
    """Process multiple deep searches in batch for article sections"""

    def __init__(self, deep_search_service: DeepSearchService):
        self.deep_search_service = deep_search_service

    def process_article_outline(
        self,
        outline_sections: List[Dict],
        base_query: str,
        max_results_per_section: int = 30
    ) -> Dict[str, DeepSearchResults]:
        """
        Process all sections of an article outline

        Args:
            outline_sections: List of dicts with 'title' and 'queries' keys
            base_query: Original article query
            max_results_per_section: Max results per section

        Returns:
            Dict mapping section title to DeepSearchResults
        """
        section_results = {}

        for i, section in enumerate(outline_sections, 1):
            section_title = section.get('title', f'Section {i}')
            section_queries = section.get('queries', [])
            section_context = section.get('description', '')

            logger.info(f"Processing section {i}/{len(outline_sections)}: {section_title}")

            # Use first query as base, or section title
            base_section_query = section_queries[0] if section_queries else section_title

            # Perform deep search
            results = self.deep_search_service.deep_search(
                base_query=base_section_query,
                section_title=section_title,
                section_context=section_context,
                max_queries=8,
                max_results_per_query=5,
                use_iterative_deepening=False
            )

            section_results[section_title] = results

            # Be nice to APIs - small delay between sections
            time.sleep(0.5)

        return section_results
