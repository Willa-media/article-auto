# Deep Search Quick Start Guide

Get started with deep search in 5 minutes!

---

## Quick Setup

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Basic Usage (No API Keys Required!)

```python
from src.search.deep_search_service import DeepSearchService
from src.search.api_implementations import create_search_providers

# Create search providers (uses free DuckDuckGo by default)
config = {'web_provider': 'duckduckgo'}
providers = create_search_providers(config)

# Initialize deep search
deep_search = DeepSearchService(providers)

# Perform deep search
results = deep_search.deep_search(
    base_query="Python web development",
    section_title="Introduction to Python Web Dev",
    section_context="Overview of Python web frameworks",
    max_queries=8,
    max_results_per_query=5
)

# View results
print(f"Found {results.unique_results} unique results")
for result in results.get_top_results(10):
    print(f"• {result.title} (score: {result.relevance_score:.2f})")
    print(f"  {result.url}\n")
```

### Step 3: Run Example

```bash
python examples/deep_search_example.py
```

---

## Adding API Keys (Optional - Better Results)

### Get Free API Keys

1. **Brave Search** (2,000 free searches/month)
   - Sign up: https://brave.com/search/api/
   - Get API key

2. **NewsAPI** (100 requests/day free)
   - Sign up: https://newsapi.org/
   - Get API key

3. **Bing Search** (1,000 requests/month free)
   - Azure account: https://portal.azure.com
   - Create Bing Search resource
   - Get subscription key

### Configure API Keys

Create `.env` file:

```bash
# Free tier APIs (recommended)
BRAVE_API_KEY=your_brave_api_key_here
NEWS_API_KEY=your_newsapi_key_here

# Or Bing Search
BING_API_KEY=your_bing_subscription_key_here

# Optional: Reddit API
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_client_secret
REDDIT_USER_AGENT=article-auto/1.0
```

Update your code:

```python
import os
from dotenv import load_dotenv

load_dotenv()

config = {
    'web_provider': 'brave',  # or 'bing'
    'brave_api_key': os.getenv('BRAVE_API_KEY'),
    'news_api_key': os.getenv('NEWS_API_KEY'),
}

providers = create_search_providers(config)
```

---

## Common Use Cases

### 1. Research a Topic

```python
results = deep_search.deep_search(
    base_query="climate change solutions",
    section_title="Solutions to Climate Change",
    max_queries=10,
    max_results_per_query=5
)

print(f"Key Insights:")
for insight in results.key_insights:
    print(f"• {insight}")
```

### 2. Batch Process Article Sections

```python
from src.search.deep_search_service import DeepSearchBatchProcessor

batch_processor = DeepSearchBatchProcessor(deep_search)

outline = [
    {'title': 'Introduction', 'queries': ['topic overview']},
    {'title': 'Benefits', 'queries': ['topic benefits']},
    {'title': 'How-to Guide', 'queries': ['how to topic']},
]

section_results = batch_processor.process_article_outline(
    outline_sections=outline,
    base_query="main topic"
)
```

### 3. Filter High-Quality Results

```python
# Get only high-scoring results
high_quality = [r for r in results.results if r.relevance_score > 0.7]

# Get only academic sources
academic = results.get_results_by_type('academic')

# Get only from .edu domains
edu_results = [r for r in results.results if '.edu' in (r.source_domain or '')]
```

---

## Search Strategies

### For Different Section Types

**Introduction/Overview:**
```python
results = deep_search.deep_search(
    base_query="topic name",
    section_context="overview and introduction"
    # Auto-generates: definition, benefits, examples queries
)
```

**How-To Guide:**
```python
results = deep_search.deep_search(
    base_query="topic name",
    section_context="step-by-step tutorial guide"
    # Auto-generates: howto, best_practices, examples queries
)
```

**Latest Trends:**
```python
results = deep_search.deep_search(
    base_query="topic name",
    section_context="latest trends and developments 2025"
    # Auto-generates: latest, expert, statistics queries
)
```

**Comparison:**
```python
results = deep_search.deep_search(
    base_query="topic A vs topic B",
    section_context="comparison of different approaches"
    # Auto-generates: comparison, benefits, challenges queries
)
```

---

## Tips for Better Results

### ✅ DO:

1. **Provide context** - Section context helps generate better queries
2. **Use 6-10 queries** - Good balance of depth and performance
3. **Enable multiple sources** - Web + Academic + News = comprehensive
4. **Filter by score** - Use relevance_score > 0.6 for quality
5. **Start free** - DuckDuckGo works great for testing

### ❌ DON'T:

1. **Over-query** - More than 15 queries has diminishing returns
2. **Skip deduplication** - You'll get duplicate results
3. **Ignore scores** - Low-scoring results are often low quality
4. **Use single source** - Limits perspective and depth
5. **Forget rate limits** - Add delays between batches

---

## Performance Tips

### Speed Up Searches

```python
# Reduce queries
max_queries=5  # instead of 10

# Reduce results per query
max_results_per_query=3  # instead of 5

# Use faster API
'web_provider': 'duckduckgo'  # faster than SerpAPI

# Disable iterative deepening
use_iterative_deepening=False
```

### Add Delays for API Limits

```python
import time

for section in sections:
    results = deep_search.deep_search(...)
    time.sleep(0.5)  # 500ms delay between sections
```

---

## Troubleshooting

### "No results found"

**Solution:** Check your API keys and internet connection

```python
# Test connection
try:
    test_results = providers['web'].search("test query", count=1)
    print(f"API working: {len(test_results)} results")
except Exception as e:
    print(f"API error: {e}")
```

### "Rate limit exceeded"

**Solution:** Add delays or upgrade API tier

```python
import time
time.sleep(1)  # Wait 1 second between requests
```

### "Poor quality results"

**Solution:** Use better APIs or filter by score

```python
# Use Brave instead of DuckDuckGo
config = {'web_provider': 'brave', 'brave_api_key': 'YOUR_KEY'}

# Or filter results
good_results = [r for r in results.results if r.relevance_score > 0.7]
```

---

## Next Steps

1. **Read the full guide**: See `DEEP_SEARCH_GUIDE.md` for detailed documentation
2. **Try examples**: Run `python examples/deep_search_example.py`
3. **Integrate with article generation**: See enhanced workflow in `src/workflow/`
4. **Add quality tools**: See recommendations in project plan

---

## Cost Calculator

### Free Tier (DuckDuckGo + Wikipedia)
- **10 articles/day**: $0/month
- **100 articles/day**: $0/month
- **1000 articles/day**: $0/month

### Brave Search Tier
- **10 articles/day** (3,000 searches/month): $5/month
- **100 articles/day** (30,000 searches/month): $150/month
- **1000 articles/day** (300,000 searches/month): $1,500/month

*Assumes 10 queries per article with 1 query per section*

---

## Support

- Full documentation: `DEEP_SEARCH_GUIDE.md`
- Examples: `examples/deep_search_example.py`
- API implementations: `src/search/api_implementations.py`
- Core service: `src/search/deep_search_service.py`

Happy searching! 🔍
