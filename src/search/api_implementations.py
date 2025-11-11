"""
Concrete implementations of search APIs for deep search integration
"""

import requests
import logging
from typing import List, Dict, Optional
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class BraveSearchAPI:
    """Brave Search API implementation"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.search.brave.com/res/v1"

    def search(self, query: str, count: int = 10) -> List[Dict]:
        """
        Perform web search using Brave

        Returns list of dicts with: title, snippet, url
        """
        headers = {
            "Accept": "application/json",
            "X-Subscription-Token": self.api_key
        }
        params = {
            "q": query,
            "count": count,
            "search_lang": "en",
            "safesearch": "moderate"
        }

        try:
            response = requests.get(
                f"{self.base_url}/web/search",
                headers=headers,
                params=params,
                timeout=10
            )
            response.raise_for_status()
            data = response.json()

            results = []
            for item in data.get('web', {}).get('results', []):
                results.append({
                    'title': item.get('title', ''),
                    'snippet': item.get('description', ''),
                    'url': item.get('url', ''),
                })

            logger.info(f"Brave Search: {len(results)} results for '{query}'")
            return results

        except Exception as e:
            logger.error(f"Brave Search error: {str(e)}")
            return []


class BingSearchAPI:
    """Bing Web Search API implementation"""

    def __init__(self, subscription_key: str):
        self.subscription_key = subscription_key
        self.endpoint = "https://api.bing.microsoft.com/v7.0/search"

    def search(self, query: str, count: int = 10) -> List[Dict]:
        """
        Perform web search using Bing

        Returns list of dicts with: title, snippet, url
        """
        headers = {"Ocp-Apim-Subscription-Key": self.subscription_key}
        params = {
            "q": query,
            "count": count,
            "responseFilter": "Webpages",
            "textDecorations": False,
            "textFormat": "Raw"
        }

        try:
            response = requests.get(
                self.endpoint,
                headers=headers,
                params=params,
                timeout=10
            )
            response.raise_for_status()
            data = response.json()

            results = []
            for item in data.get('webPages', {}).get('value', []):
                results.append({
                    'title': item.get('name', ''),
                    'snippet': item.get('snippet', ''),
                    'url': item.get('url', ''),
                })

            logger.info(f"Bing Search: {len(results)} results for '{query}'")
            return results

        except Exception as e:
            logger.error(f"Bing Search error: {str(e)}")
            return []


class DuckDuckGoSearchAPI:
    """DuckDuckGo Search using duckduckgo-search library"""

    def __init__(self):
        try:
            from duckduckgo_search import DDGS
            self.ddgs_class = DDGS
        except ImportError:
            logger.error("duckduckgo-search library not installed. Run: pip install duckduckgo-search")
            self.ddgs_class = None

    def search(self, query: str, count: int = 10) -> List[Dict]:
        """
        Perform web search using DuckDuckGo

        Returns list of dicts with: title, snippet, url
        """
        if not self.ddgs_class:
            return []

        try:
            with self.ddgs_class() as ddgs:
                raw_results = list(ddgs.text(query, max_results=count))

            results = []
            for item in raw_results:
                results.append({
                    'title': item.get('title', ''),
                    'snippet': item.get('body', ''),
                    'url': item.get('href', ''),
                })

            logger.info(f"DuckDuckGo Search: {len(results)} results for '{query}'")
            return results

        except Exception as e:
            logger.error(f"DuckDuckGo Search error: {str(e)}")
            return []


class NewsAPISearch:
    """NewsAPI.org implementation"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://newsapi.org/v2"

    def search_everything(self, query: str, days_back: int = 7) -> List[Dict]:
        """
        Search news articles

        Returns list of dicts with: title, description, url, publishedAt, source, author
        """
        from_date = (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d')

        params = {
            'q': query,
            'from': from_date,
            'sortBy': 'relevancy',
            'language': 'en',
            'pageSize': 100,
            'apiKey': self.api_key
        }

        try:
            response = requests.get(
                f"{self.base_url}/everything",
                params=params,
                timeout=10
            )
            response.raise_for_status()
            data = response.json()

            articles = data.get('articles', [])
            logger.info(f"NewsAPI: {len(articles)} articles for '{query}'")
            return articles

        except Exception as e:
            logger.error(f"NewsAPI error: {str(e)}")
            return []

    def get_top_headlines(self, query: str, category: str = None) -> List[Dict]:
        """Get top headlines"""
        params = {
            'q': query,
            'language': 'en',
            'pageSize': 100,
            'apiKey': self.api_key
        }

        if category:
            params['category'] = category

        try:
            response = requests.get(
                f"{self.base_url}/top-headlines",
                params=params,
                timeout=10
            )
            response.raise_for_status()
            data = response.json()

            articles = data.get('articles', [])
            logger.info(f"NewsAPI Headlines: {len(articles)} articles")
            return articles

        except Exception as e:
            logger.error(f"NewsAPI Headlines error: {str(e)}")
            return []


class SemanticScholarAPI:
    """Semantic Scholar API for academic papers"""

    def __init__(self):
        self.base_url = "https://api.semanticscholar.org/graph/v1"

    def search_papers(self, query: str, limit: int = 10) -> List[Dict]:
        """
        Search academic papers

        Returns list of dicts with: title, abstract, authors, year, citationCount, url
        """
        params = {
            "query": query,
            "limit": limit,
            "fields": "title,abstract,authors,year,citationCount,url,venue,publicationDate"
        }

        try:
            response = requests.get(
                f"{self.base_url}/paper/search",
                params=params,
                timeout=15
            )
            response.raise_for_status()
            data = response.json()

            papers = data.get('data', [])
            logger.info(f"Semantic Scholar: {len(papers)} papers for '{query}'")
            return papers

        except Exception as e:
            logger.error(f"Semantic Scholar error: {str(e)}")
            return []


class ArxivAPI:
    """arXiv API for preprints"""

    def __init__(self):
        try:
            import arxiv
            self.arxiv = arxiv
        except ImportError:
            logger.error("arxiv library not installed. Run: pip install arxiv")
            self.arxiv = None

    def search(self, query: str, max_results: int = 10) -> List[Dict]:
        """
        Search arXiv papers

        Returns list of dicts with: title, summary, authors, published, pdf_url, url
        """
        if not self.arxiv:
            return []

        try:
            search = self.arxiv.Search(
                query=query,
                max_results=max_results,
                sort_by=self.arxiv.SortCriterion.Relevance
            )

            results = []
            for result in search.results():
                results.append({
                    'title': result.title,
                    'authors': [author.name for author in result.authors],
                    'summary': result.summary,
                    'published': result.published,
                    'pdf_url': result.pdf_url,
                    'url': result.entry_id,
                    'year': result.published.year
                })

            logger.info(f"arXiv: {len(results)} papers for '{query}'")
            return results

        except Exception as e:
            logger.error(f"arXiv error: {str(e)}")
            return []


class WikipediaAPI:
    """Wikipedia API"""

    def __init__(self):
        try:
            import wikipedia
            self.wikipedia = wikipedia
        except ImportError:
            logger.error("wikipedia library not installed. Run: pip install wikipedia")
            self.wikipedia = None

    def search(self, query: str, results: int = 10) -> List[str]:
        """Search Wikipedia and return page titles"""
        if not self.wikipedia:
            return []

        try:
            titles = self.wikipedia.search(query, results=results)
            logger.info(f"Wikipedia: {len(titles)} results for '{query}'")
            return titles
        except Exception as e:
            logger.error(f"Wikipedia search error: {str(e)}")
            return []

    def get_summary(self, topic: str, sentences: int = 3) -> str:
        """Get summary of a Wikipedia page"""
        if not self.wikipedia:
            return ""

        try:
            return self.wikipedia.summary(topic, sentences=sentences)
        except self.wikipedia.exceptions.DisambiguationError as e:
            # Try the first option
            if e.options:
                return self.wikipedia.summary(e.options[0], sentences=sentences)
            return ""
        except self.wikipedia.exceptions.PageError:
            return ""
        except Exception as e:
            logger.error(f"Wikipedia summary error: {str(e)}")
            return ""

    def get_page(self, title: str) -> Optional[Dict]:
        """Get full page content"""
        if not self.wikipedia:
            return None

        try:
            page = self.wikipedia.page(title)
            return {
                'title': page.title,
                'content': page.content,
                'url': page.url,
                'references': page.references,
                'links': page.links
            }
        except Exception as e:
            logger.error(f"Wikipedia page error: {str(e)}")
            return None


class RedditAPI:
    """Reddit API using PRAW"""

    def __init__(self, client_id: str, client_secret: str, user_agent: str):
        try:
            import praw
            self.reddit = praw.Reddit(
                client_id=client_id,
                client_secret=client_secret,
                user_agent=user_agent
            )
        except ImportError:
            logger.error("praw library not installed. Run: pip install praw")
            self.reddit = None

    def search_posts(self, query: str, subreddit: str = "all", limit: int = 25) -> List[Dict]:
        """
        Search Reddit posts

        Returns list of dicts with: title, selftext, score, url, num_comments, created
        """
        if not self.reddit:
            return []

        try:
            subreddit_obj = self.reddit.subreddit(subreddit)
            results = []

            for submission in subreddit_obj.search(query, limit=limit, sort='relevance'):
                results.append({
                    'title': submission.title,
                    'selftext': submission.selftext,
                    'score': submission.score,
                    'url': f"https://reddit.com{submission.permalink}",
                    'num_comments': submission.num_comments,
                    'created': datetime.fromtimestamp(submission.created_utc)
                })

            logger.info(f"Reddit: {len(results)} posts for '{query}'")
            return results

        except Exception as e:
            logger.error(f"Reddit error: {str(e)}")
            return []


class SerpAPISearch:
    """SerpAPI - Google Search scraping"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        try:
            from serpapi import GoogleSearch
            self.GoogleSearch = GoogleSearch
        except ImportError:
            logger.error("serpapi library not installed. Run: pip install google-search-results")
            self.GoogleSearch = None

    def search(self, query: str, count: int = 10) -> List[Dict]:
        """
        Perform Google search via SerpAPI

        Returns list of dicts with: title, snippet, url
        """
        if not self.GoogleSearch:
            return []

        params = {
            "q": query,
            "api_key": self.api_key,
            "num": count,
            "hl": "en"
        }

        try:
            search = self.GoogleSearch(params)
            results_data = search.get_dict()

            results = []
            for item in results_data.get('organic_results', []):
                results.append({
                    'title': item.get('title', ''),
                    'snippet': item.get('snippet', ''),
                    'url': item.get('link', ''),
                })

            # Also capture related questions
            related_questions = []
            for q in results_data.get('related_questions', []):
                related_questions.append({
                    'question': q.get('question', ''),
                    'snippet': q.get('snippet', ''),
                    'url': q.get('link', '')
                })

            logger.info(f"SerpAPI: {len(results)} results, {len(related_questions)} related questions")

            # Add related questions as results too
            results.extend(related_questions)

            return results

        except Exception as e:
            logger.error(f"SerpAPI error: {str(e)}")
            return []


# Factory function to create search providers
def create_search_providers(config: Dict) -> Dict:
    """
    Factory function to create search provider instances based on config

    Args:
        config: Dict with API keys and settings

    Returns:
        Dict of initialized search providers
    """
    providers = {}

    # Web search - choose primary provider
    web_provider = config.get('web_provider', 'duckduckgo')

    if web_provider == 'brave' and config.get('brave_api_key'):
        providers['web'] = BraveSearchAPI(config['brave_api_key'])
    elif web_provider == 'bing' and config.get('bing_api_key'):
        providers['web'] = BingSearchAPI(config['bing_api_key'])
    elif web_provider == 'serpapi' and config.get('serpapi_key'):
        providers['web'] = SerpAPISearch(config['serpapi_key'])
    else:
        # Fallback to DuckDuckGo (free, no key needed)
        providers['web'] = DuckDuckGoSearchAPI()
        logger.info("Using DuckDuckGo as web search provider (free)")

    # News search
    if config.get('news_api_key'):
        providers['news'] = NewsAPISearch(config['news_api_key'])

    # Academic search
    providers['academic'] = SemanticScholarAPI()

    # Wikipedia
    providers['wikipedia'] = WikipediaAPI()

    # Reddit (optional)
    if all(k in config for k in ['reddit_client_id', 'reddit_client_secret', 'reddit_user_agent']):
        providers['reddit'] = RedditAPI(
            config['reddit_client_id'],
            config['reddit_client_secret'],
            config['reddit_user_agent']
        )

    logger.info(f"Initialized search providers: {list(providers.keys())}")

    return providers
