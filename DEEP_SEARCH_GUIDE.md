# Deep Search Implementation Guide

## Overview

Deep Search is a sophisticated multi-layered search strategy that goes far beyond simple keyword searches. It combines query expansion, multi-source aggregation, relevance scoring, and intelligent deduplication to gather comprehensive, high-quality information for article generation.

---

## Table of Contents

1. [What is Deep Search?](#what-is-deep-search)
2. [How Deep Search Works](#how-deep-search-works)
3. [Search API Options](#search-api-options)
4. [Implementation Architecture](#implementation-architecture)
5. [Usage Examples](#usage-examples)
6. [Configuration](#configuration)
7. [Best Practices](#best-practices)
8. [Performance Optimization](#performance-optimization)

---

## What is Deep Search?

Deep Search is a research methodology that:

- **Generates multiple targeted queries** from a single topic
- **Searches across multiple sources** (web, academic, news, etc.)
- **Aggregates and deduplicates** results intelligently
- **Scores results by relevance** and authority
- **Extracts key insights** automatically
- **Provides comprehensive coverage** of a topic

### Traditional Search vs. Deep Search

| Traditional Search | Deep Search |
|-------------------|-------------|
| Single query | 5-15 related queries |
| One source | Multiple sources (web, academic, news, etc.) |
| First 10 results | 50-200+ aggregated results |
| Manual filtering | Automatic relevance scoring |
| Surface-level | Comprehensive depth |

---

## How Deep Search Works

### Step 1: Query Expansion

Takes a base query and generates multiple targeted variations:

```
Base Query: "Python web development"

Generated Queries:
1. "Python web development" (primary, priority: 5)
2. "Python web development best practices" (best_practices, priority: 3)
3. "how to Python web development" (howto, priority: 4)
4. "Python web development examples" (examples, priority: 3)
5. "Python web development tutorial" (howto, priority: 4)
6. "Python web development benefits" (benefits, priority: 3)
7. "latest Python web development" (latest, priority: 2)
8. "Python web development statistics" (statistics, priority: 3)
```

**Query Types:**
- `primary` - The original query
- `definition` - What is X, X meaning
- `howto` - How to X, X tutorial
- `benefits` - Why X, X advantages
- `challenges` - X problems, X disadvantages
- `comparison` - X vs Y, X alternatives
- `examples` - X examples, X use cases
- `statistics` - X data, X trends
- `best_practices` - X tips, X techniques
- `latest` - Latest X, X 2025
- `expert` - X expert opinion, X review

### Step 2: Context-Aware Expansion

The system automatically detects what types of queries to generate based on section context:

```python
Section: "Introduction to Machine Learning"
Context: "overview of ML concepts and applications"
→ Generates: definition, benefits, examples queries

Section: "How to Build a REST API"
Context: "step-by-step tutorial for creating APIs"
→ Generates: howto, best_practices, examples queries

Section: "Latest AI Trends in 2025"
Context: "current developments and future predictions"
→ Generates: latest, expert, statistics queries
```

### Step 3: Multi-Source Search

Executes all queries across multiple sources:

```
For each expanded query:
  ├─ Web Search (Brave/Bing/DuckDuckGo)
  ├─ News Search (NewsAPI/GDELT)
  ├─ Academic Search (Semantic Scholar/arXiv)
  ├─ Wikipedia Search
  └─ Community Search (Reddit) [optional]
```

**Example execution:**
```
Query: "Python web development best practices"
  ├─ Web: 5 results from Brave Search
  ├─ News: 3 results from NewsAPI
  ├─ Academic: 2 results from Semantic Scholar
  └─ Wikipedia: 2 results

Query: "how to Python web development"
  ├─ Web: 5 results
  ├─ News: 1 result
  └─ Wikipedia: 3 results

... (8 total queries)

Total: 120 raw results
```

### Step 4: Result Aggregation & Deduplication

Combines results and removes duplicates:

```python
# Deduplication strategies:
1. Content hash - MD5 of (title + snippet)
2. URL matching - Same URL = duplicate
3. Similarity threshold - 90%+ similar content

120 raw results → 45 unique results
```

### Step 5: Relevance Scoring

Calculates relevance score (0.0 - 1.0) based on:

| Factor | Weight | Description |
|--------|--------|-------------|
| Source Type | 30% | Academic > Wikipedia > News > Web > Reddit |
| Domain Authority | 40% | .edu/.gov (0.90), nature.com (0.95), default (0.50) |
| Recency | 10% | 1.0 (<30 days), 0.9 (<90 days), decreasing |
| Title Quality | 10% | Length and descriptiveness |
| Snippet Quality | 10% | Length and detail |

**Example scores:**
```
1. Nature.com academic paper (0.85)
2. MIT.edu article (0.82)
3. Wikipedia page (0.78)
4. Stack Overflow answer (0.72)
5. Medium blog post (0.58)
```

### Step 6: Iterative Deepening (Optional)

Generates follow-up queries based on initial results:

```python
Initial results contain frequent terms: "FastAPI", "async", "SQLAlchemy"

Follow-up queries:
1. "Python web development FastAPI"
2. "Python web development async"
3. "Python web development SQLAlchemy"

→ Additional 15 results added
```

### Step 7: Information Extraction

Automatically extracts:
- **Key insights** - Important facts from top results
- **Top sources** - Most authoritative domains
- **Common themes** - Recurring topics
- **Data points** - Statistics and numbers

---

## Search API Options

### Recommended Setup

#### 🆓 Free Tier (Development)

```yaml
Primary: DuckDuckGo (unlimited, no key)
Backup: Bing Search (1,000 free/month)
News: NewsAPI (100/day free)
Academic: Semantic Scholar (free)
Wikipedia: Free
```

**Cost: $0/month**
**Quality: Good**
**Limit: ~3,000 searches/month**

#### 💰 Paid Tier (Production - Low Volume)

```yaml
Primary: Brave Search (2,000 free + $5/1k)
Backup: DuckDuckGo (unlimited free)
News: NewsAPI (100/day free)
Academic: Semantic Scholar (free)
Wikipedia: Free
Reddit: Free
```

**Cost: ~$50/month for 10,000 searches**
**Quality: Excellent**
**Limit: Scalable**

#### 🚀 Premium Tier (Production - High Volume)

```yaml
Primary: SerpAPI ($50/month for 5k searches)
Backup: Brave Search
News: NewsAPI Pro ($449/month)
Academic: Semantic Scholar (free)
Wikipedia: Free
Reddit: Free
```

**Cost: ~$500-1,000/month**
**Quality: Best (Google results)**
**Limit: High volume**

### API Comparison

| API | Free Tier | Cost | Quality | Speed | Best For |
|-----|-----------|------|---------|-------|----------|
| **DuckDuckGo** | Unlimited | Free | Good | Fast | Development, backup |
| **Brave Search** | 2,000/mo | $5/1k | Excellent | Fast | Primary production |
| **Bing Search** | 1,000/mo | $3/1k | Excellent | Fast | Primary/backup |
| **SerpAPI** | 100/mo | $50/5k | Excellent | Medium | Google results |
| **NewsAPI** | 100/day | $449/mo | Excellent | Fast | News only |
| **Semantic Scholar** | Unlimited | Free | Excellent | Fast | Academic only |
| **Wikipedia** | Unlimited | Free | Excellent | Fast | Background info |
| **Reddit** | Free | Free | Good | Medium | Community insights |

---

## Implementation Architecture

### Core Components

```
deep_search_service.py
├── QueryExpansionService
│   ├── expand_query()
│   ├── generate_follow_up_queries()
│   └── _auto_detect_expansion_types()
│
├── ResultAggregator
│   ├── aggregate_results()
│   ├── _deduplicate_results()
│   └── _calculate_relevance_scores()
│
├── DeepSearchService
│   ├── deep_search()
│   ├── _search_all_sources()
│   └── _extract_key_insights()
│
└── DeepSearchBatchProcessor
    └── process_article_outline()
```

### Data Models

```python
@dataclass
class DeepSearchQuery:
    query: str
    query_type: str
    priority: int (1-5)
    section_context: str

@dataclass
class SearchResultItem:
    title: str
    snippet: str
    url: str
    source_type: str
    relevance_score: float (0.0-1.0)
    published_date: Optional[datetime]
    author: Optional[str]
    source_domain: Optional[str]

@dataclass
class DeepSearchResults:
    section_title: str
    queries_used: List[str]
    total_results: int
    unique_results: int
    results: List[SearchResultItem]
    key_insights: List[str]
    top_sources: List[str]
    search_duration: float
```

---

## Usage Examples

### Example 1: Basic Deep Search

```python
from src.search.deep_search_service import DeepSearchService
from src.search.api_implementations import create_search_providers

# Configure APIs
config = {
    'web_provider': 'duckduckgo',  # or 'brave', 'bing', 'serpapi'
    'brave_api_key': 'YOUR_KEY',
    'news_api_key': 'YOUR_KEY',
}

# Initialize
providers = create_search_providers(config)
deep_search = DeepSearchService(providers)

# Perform deep search
results = deep_search.deep_search(
    base_query="Python async programming",
    section_title="Asynchronous Python",
    section_context="This section explains async/await in Python",
    max_queries=8,
    max_results_per_query=5
)

# Access results
print(f"Found {results.unique_results} unique results")
for result in results.get_top_results(10):
    print(f"{result.title} (score: {result.relevance_score:.3f})")
```

### Example 2: Batch Processing Article Sections

```python
from src.search.deep_search_service import DeepSearchBatchProcessor

# Define article outline
outline = [
    {
        'title': 'Introduction',
        'description': 'Overview of the topic',
        'queries': ['topic overview', 'what is topic']
    },
    {
        'title': 'Benefits',
        'description': 'Advantages and use cases',
        'queries': ['topic benefits', 'topic advantages']
    },
    {
        'title': 'Implementation',
        'description': 'How to implement',
        'queries': ['how to implement topic', 'topic tutorial']
    }
]

# Process all sections
batch_processor = DeepSearchBatchProcessor(deep_search)
all_results = batch_processor.process_article_outline(
    outline_sections=outline,
    base_query="main topic",
    max_results_per_section=30
)

# Access results per section
for section_title, section_results in all_results.items():
    print(f"{section_title}: {section_results.unique_results} results")
```

### Example 3: Custom Query Expansion

```python
from src.search.deep_search_service import QueryExpansionService

expander = QueryExpansionService()

# Expand with specific types
queries = expander.expand_query(
    base_query="machine learning",
    section_context="This is a how-to guide section",
    expansion_types=['howto', 'best_practices', 'examples'],
    max_queries=10
)

for q in queries:
    print(f"[{q.priority}⭐] {q.query_type}: {q.query}")
```

### Example 4: Filter Results by Quality

```python
# Get only high-quality results (score > 0.7)
high_quality = [r for r in results.results if r.relevance_score > 0.7]

# Get only academic sources
academic = results.get_results_by_type('academic')

# Get results from authoritative domains
edu_results = [r for r in results.results if '.edu' in r.source_domain]
```

---

## Configuration

### config/config.yaml

```yaml
search_apis:
  # Primary web search provider
  web_provider: "brave"  # brave, bing, serpapi, duckduckgo

  # API keys
  brave_api_key: "${BRAVE_API_KEY}"
  bing_api_key: "${BING_API_KEY}"
  serpapi_key: "${SERPAPI_KEY}"
  news_api_key: "${NEWS_API_KEY}"

  # Reddit (optional)
  reddit_client_id: "${REDDIT_CLIENT_ID}"
  reddit_client_secret: "${REDDIT_CLIENT_SECRET}"
  reddit_user_agent: "article-auto/1.0"

deep_search:
  # Query expansion
  max_queries_per_section: 10
  auto_detect_expansion_types: true

  # Search execution
  max_results_per_query: 5
  enable_iterative_deepening: false
  search_timeout_seconds: 10

  # Result processing
  enable_deduplication: true
  min_relevance_score: 0.0
  max_results_per_section: 50

  # Source selection
  include_sources:
    - web
    - academic
    - news
    - wikipedia

  # Domain authority customization
  custom_domain_scores:
    yourdomain.com: 0.85
    trusted-source.org: 0.90
```

### .env

```bash
# Search API Keys
BRAVE_API_KEY=your_brave_api_key_here
BING_API_KEY=your_bing_subscription_key_here
SERPAPI_KEY=your_serpapi_key_here
NEWS_API_KEY=your_newsapi_key_here

# Reddit API (optional)
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_client_secret
REDDIT_USER_AGENT=article-auto/1.0
```

---

## Best Practices

### 1. Query Expansion Strategy

**✅ DO:**
- Let the system auto-detect expansion types based on context
- Use 6-10 expanded queries for comprehensive coverage
- Prioritize query types that match your section context

**❌ DON'T:**
- Generate too many queries (>15) - diminishing returns
- Use generic queries without context
- Ignore query priority scores

### 2. Source Selection

**✅ DO:**
- Use multiple source types for diverse perspectives
- Include academic sources for credibility
- Add Wikipedia for background information

**❌ DON'T:**
- Rely on a single source type
- Skip academic sources for technical topics
- Ignore news sources for current topics

### 3. Result Processing

**✅ DO:**
- Enable deduplication to avoid redundant information
- Filter by relevance score (>0.6 for quality content)
- Extract key insights from top 20 results

**❌ DON'T:**
- Use all results without filtering
- Ignore relevance scores
- Process more than 50 results per section (information overload)

### 4. Performance

**✅ DO:**
- Use batch processing for multiple sections
- Add small delays between searches (0.5s)
- Cache results when appropriate

**❌ DON'T:**
- Search serially when batch processing is available
- Hammer APIs without rate limiting
- Re-search the same query multiple times

### 5. API Selection

**✅ DO:**
- Start with free tier (DuckDuckGo) for development
- Upgrade to Brave/Bing for production
- Use fallback providers for reliability

**❌ DON'T:**
- Use expensive APIs without testing free options
- Put all API keys in code (use .env)
- Exceed free tier limits without monitoring

---

## Performance Optimization

### Parallel Search Execution

```python
import concurrent.futures

def search_parallel(queries, provider):
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        futures = {executor.submit(provider.search, q): q for q in queries}
        results = []
        for future in concurrent.futures.as_completed(futures):
            results.extend(future.result())
    return results
```

### Caching Strategy

```python
from functools import lru_cache
from datetime import datetime, timedelta

class CachedDeepSearch:
    def __init__(self, deep_search_service, cache_ttl_hours=24):
        self.service = deep_search_service
        self.cache = {}
        self.cache_ttl = timedelta(hours=cache_ttl_hours)

    def search(self, query, **kwargs):
        cache_key = f"{query}:{hash(frozenset(kwargs.items()))}"

        if cache_key in self.cache:
            cached_time, cached_result = self.cache[cache_key]
            if datetime.now() - cached_time < self.cache_ttl:
                return cached_result

        result = self.service.deep_search(query, **kwargs)
        self.cache[cache_key] = (datetime.now(), result)
        return result
```

### Rate Limiting

```python
import time
from functools import wraps

def rate_limit(calls_per_minute):
    min_interval = 60.0 / calls_per_minute
    last_called = [0.0]

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            elapsed = time.time() - last_called[0]
            left_to_wait = min_interval - elapsed
            if left_to_wait > 0:
                time.sleep(left_to_wait)
            result = func(*args, **kwargs)
            last_called[0] = time.time()
            return result
        return wrapper
    return decorator

@rate_limit(calls_per_minute=60)
def search_with_rate_limit(query):
    return provider.search(query)
```

### Batch Processing Optimization

```python
# Process sections in parallel (use with caution for API limits)
def process_sections_parallel(sections, max_workers=3):
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(deep_search.deep_search, s['queries'][0], s['title']): s
            for s in sections
        }
        results = {}
        for future in concurrent.futures.as_completed(futures):
            section = futures[future]
            results[section['title']] = future.result()
    return results
```

---

## Troubleshooting

### Issue: Too few results

**Solutions:**
1. Increase `max_queries` (default 8 → 12)
2. Increase `max_results_per_query` (default 5 → 10)
3. Enable `iterative_deepening=True`
4. Add more source types
5. Lower `min_relevance_score` threshold

### Issue: Poor quality results

**Solutions:**
1. Filter by `relevance_score > 0.7`
2. Use only high-authority sources (.edu, .gov)
3. Focus on academic and wikipedia sources
4. Improve query expansion context
5. Use SerpAPI instead of DuckDuckGo

### Issue: Slow performance

**Solutions:**
1. Reduce `max_queries` (12 → 6)
2. Reduce `max_results_per_query` (10 → 5)
3. Disable `iterative_deepening`
4. Use faster APIs (Brave over SerpAPI)
5. Implement caching
6. Use parallel execution

### Issue: API rate limits

**Solutions:**
1. Add delays between requests (0.5-1s)
2. Implement exponential backoff
3. Use multiple API keys (rotation)
4. Upgrade API tier
5. Add fallback providers

### Issue: Many duplicate results

**Solutions:**
1. Ensure `dedup=True` in aggregator
2. Lower similarity threshold
3. Check content hash implementation
4. Filter by domain (one result per domain)

---

## Advanced Techniques

### Custom Relevance Scoring

```python
class CustomResultAggregator(ResultAggregator):
    def _calculate_relevance_scores(self, results):
        for result in results:
            score = 0.0

            # Your custom scoring logic
            if 'python' in result.title.lower():
                score += 0.2
            if result.published_date and result.published_date.year == 2025:
                score += 0.3

            result.relevance_score = min(score, 1.0)

        return results
```

### Query Generation with LLM

```python
def generate_queries_with_llm(base_query, section_context, num_queries=8):
    """Use Claude/GPT to generate better queries"""
    prompt = f"""Generate {num_queries} search queries for researching:
    Topic: {base_query}
    Context: {section_context}

    Generate diverse queries covering:
    - Definitions and basics
    - Practical examples
    - Best practices
    - Latest trends
    - Expert opinions
    """
    # Use Claude API to generate queries
    # queries = call_claude_api(prompt)
    return queries
```

### Result Post-Processing

```python
def extract_structured_data(results):
    """Extract structured information from results"""
    data = {
        'statistics': [],
        'quotes': [],
        'examples': [],
        'definitions': []
    }

    for result in results:
        # Extract statistics (numbers with units)
        stats = re.findall(r'\d+\.?\d*\s*(?:%|percent|million|billion)', result.snippet)
        data['statistics'].extend(stats)

        # Extract quotes
        quotes = re.findall(r'"([^"]+)"', result.snippet)
        data['quotes'].extend(quotes)

    return data
```

---

## Conclusion

Deep Search transforms simple keyword searches into comprehensive research operations, providing the depth and breadth needed for high-quality article generation. By combining query expansion, multi-source aggregation, intelligent scoring, and automated insights extraction, it ensures your articles are well-researched and authoritative.

For implementation examples, see `examples/deep_search_example.py`.

For API setup, see `src/search/api_implementations.py`.

For core logic, see `src/search/deep_search_service.py`.
