"""
GitHub service for fetching content from public and private repositories.

Supports authentication via Personal Access Token (PAT) to access private repos.
"""

import base64
import logging
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import json

logger = logging.getLogger(__name__)

GITHUB_API_BASE = "https://api.github.com"


@dataclass
class GitHubRepoContent:
    """Content extracted from a GitHub repository."""

    repo: str
    description: str
    readme: str
    topics: List[str] = field(default_factory=list)
    files: List[Dict[str, str]] = field(default_factory=list)
    is_private: bool = False

    def to_search_data(self) -> Dict[str, Any]:
        """Convert to search data format compatible with ArticleGenerator."""
        snippets = []
        sources = []

        if self.readme:
            snippets.append(self.readme[:500])

        for f in self.files:
            if f.get("content"):
                snippets.append(f["content"][:300])
            sources.append({"title": f["path"], "url": f.get("html_url", "")})

        summary = self.description or (self.readme[:200] if self.readme else "")

        return {
            "titles": [self.repo],
            "snippets": snippets,
            "sources": sources,
            "summary": summary,
            "total_results": len(snippets),
            "github_repo": self.repo,
            "github_topics": self.topics,
            "is_private": self.is_private,
        }


class GitHubService:
    """
    Service for fetching content from GitHub repositories.

    Supports both public repositories and private repositories
    authenticated via a Personal Access Token (PAT).
    """

    def __init__(self, token: Optional[str] = None):
        """
        Initialize the GitHub service.

        Args:
            token: GitHub Personal Access Token for private repo access.
                   Leave None for public repos only.
        """
        self.token = token
        if token:
            logger.info("GitHubService initialized with authentication (private repo access enabled)")
        else:
            logger.info("GitHubService initialized without token (public repos only)")

    def _request(self, path: str) -> Dict[str, Any]:
        """
        Make an authenticated GitHub API request.

        Args:
            path: API path (e.g. '/repos/owner/repo')

        Returns:
            Parsed JSON response

        Raises:
            ValueError: On HTTP errors (e.g. 404 not found, 401 unauthorized)
        """
        url = f"{GITHUB_API_BASE}{path}"
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"

        req = Request(url, headers=headers)
        try:
            with urlopen(req, timeout=15) as resp:
                return json.loads(resp.read().decode())
        except HTTPError as e:
            if e.code == 401:
                raise ValueError(
                    "GitHub authentication failed. Check your GITHUB_TOKEN."
                ) from e
            if e.code == 403:
                raise ValueError(
                    "GitHub access forbidden. Your token may lack the required scopes."
                ) from e
            if e.code == 404:
                raise ValueError(
                    f"Repository not found or not accessible: {path}. "
                    "For private repos, ensure GITHUB_TOKEN is set."
                ) from e
            raise ValueError(f"GitHub API error {e.code}: {e.reason}") from e
        except URLError as e:
            raise ValueError(f"Network error reaching GitHub API: {e.reason}") from e

    def get_repo_info(self, owner: str, repo: str) -> Dict[str, Any]:
        """
        Fetch repository metadata.

        Args:
            owner: Repository owner (user or org)
            repo: Repository name

        Returns:
            Repository metadata dict
        """
        logger.info(f"Fetching repo info for {owner}/{repo}")
        return self._request(f"/repos/{owner}/{repo}")

    def get_readme(self, owner: str, repo: str) -> str:
        """
        Fetch and decode the README content.

        Args:
            owner: Repository owner
            repo: Repository name

        Returns:
            README content as plain text, or empty string if not found
        """
        try:
            data = self._request(f"/repos/{owner}/{repo}/readme")
            content = data.get("content", "")
            encoding = data.get("encoding", "base64")
            if encoding == "base64":
                return base64.b64decode(content).decode("utf-8", errors="replace")
            return content
        except ValueError as e:
            if "not found" in str(e).lower():
                logger.warning(f"No README found for {owner}/{repo}")
                return ""
            raise

    def get_file_contents(
        self, owner: str, repo: str, paths: List[str]
    ) -> List[Dict[str, str]]:
        """
        Fetch contents of specific files from the repository.

        Args:
            owner: Repository owner
            repo: Repository name
            paths: List of file paths within the repo

        Returns:
            List of dicts with 'path', 'content', and 'html_url'
        """
        results = []
        for path in paths:
            try:
                data = self._request(f"/repos/{owner}/{repo}/contents/{path}")
                content = data.get("content", "")
                encoding = data.get("encoding", "base64")
                if encoding == "base64":
                    decoded = base64.b64decode(content).decode("utf-8", errors="replace")
                else:
                    decoded = content
                results.append(
                    {
                        "path": path,
                        "content": decoded,
                        "html_url": data.get("html_url", ""),
                    }
                )
            except ValueError as e:
                logger.warning(f"Could not fetch {path}: {e}")
        return results

    def get_repo_content(
        self,
        owner: str,
        repo: str,
        extra_files: Optional[List[str]] = None,
    ) -> GitHubRepoContent:
        """
        Fetch all relevant content from a repository.

        Args:
            owner: Repository owner
            repo: Repository name
            extra_files: Additional file paths to fetch beyond the README

        Returns:
            GitHubRepoContent with all fetched data
        """
        logger.info(f"Fetching content from {'private' if self.token else 'public'} repo {owner}/{repo}")

        # Repo metadata
        info = self.get_repo_info(owner, repo)
        description = info.get("description") or ""
        topics = info.get("topics") or []
        is_private = info.get("private", False)

        if is_private and not self.token:
            raise ValueError(
                f"{owner}/{repo} is a private repository. "
                "Set GITHUB_TOKEN to access private repos."
            )

        # README
        readme = self.get_readme(owner, repo)

        # Extra files
        files = []
        if extra_files:
            files = self.get_file_contents(owner, repo, extra_files)

        logger.info(
            f"Fetched repo content: description={bool(description)}, "
            f"readme={bool(readme)}, files={len(files)}, private={is_private}"
        )

        return GitHubRepoContent(
            repo=f"{owner}/{repo}",
            description=description,
            readme=readme,
            topics=topics,
            files=files,
            is_private=is_private,
        )

    @staticmethod
    def parse_repo_arg(repo_arg: str):
        """
        Parse 'owner/repo' string into (owner, repo) tuple.

        Args:
            repo_arg: Repository in 'owner/repo' format

        Returns:
            (owner, repo) tuple

        Raises:
            ValueError: If format is invalid
        """
        parts = repo_arg.strip().split("/")
        if len(parts) != 2 or not all(parts):
            raise ValueError(
                f"Invalid repository format '{repo_arg}'. Expected 'owner/repo'."
            )
        return parts[0], parts[1]
