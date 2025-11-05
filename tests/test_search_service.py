"""Tests for search service."""

import pytest
from src.search.search_service import SearchService, SearchResult


def test_search_result_creation():
    """Test SearchResult dataclass creation."""
    result = SearchResult(
        title="Test Title",
        snippet="Test snippet",
        url="https://example.com",
        position=1,
    )

    assert result.title == "Test Title"
    assert result.snippet == "Test snippet"
    assert result.url == "https://example.com"
    assert result.position == 1


def test_search_result_to_dict():
    """Test SearchResult to_dict method."""
    result = SearchResult(
        title="Test",
        snippet="Snippet",
        url="https://example.com",
        position=1,
    )

    data = result.to_dict()

    assert isinstance(data, dict)
    assert data["title"] == "Test"
    assert data["url"] == "https://example.com"


def test_search_service_initialization():
    """Test SearchService initialization."""
    service = SearchService(max_results=5)

    assert service.max_results == 5


def test_parse_search_results():
    """Test parsing search results."""
    service = SearchService()

    mock_data = [
        {"title": "Result 1", "snippet": "Snippet 1", "url": "https://example.com/1"},
        {"title": "Result 2", "snippet": "Snippet 2", "url": "https://example.com/2"},
    ]

    results = service.parse_search_results(mock_data)

    assert len(results) == 2
    assert isinstance(results[0], SearchResult)
    assert results[0].title == "Result 1"
    assert results[1].position == 2


def test_parse_search_results_with_limit():
    """Test parsing with max_results limit."""
    service = SearchService(max_results=2)

    mock_data = [
        {"title": f"Result {i}", "snippet": f"Snippet {i}", "url": f"https://example.com/{i}"}
        for i in range(5)
    ]

    results = service.parse_search_results(mock_data)

    assert len(results) == 2  # Should be limited to max_results


def test_extract_key_information():
    """Test extracting key information from results."""
    service = SearchService()

    results = [
        SearchResult("Title 1", "Snippet 1", "https://example.com/1", 1),
        SearchResult("Title 2", "Snippet 2", "https://example.com/2", 2),
    ]

    info = service.extract_key_information(results)

    assert "titles" in info
    assert "snippets" in info
    assert "sources" in info
    assert "summary" in info
    assert info["total_results"] == 2
    assert len(info["titles"]) == 2


def test_extract_key_information_empty():
    """Test extracting info from empty results."""
    service = SearchService()

    info = service.extract_key_information([])

    assert info["titles"] == []
    assert info["snippets"] == []
    assert info["summary"] == ""


def test_format_sources_list():
    """Test formatting sources as HTML list."""
    service = SearchService()

    results = [
        SearchResult("Source 1", "Snippet 1", "https://example.com/1", 1),
        SearchResult("Source 2", "Snippet 2", "https://example.com/2", 2),
    ]

    html = service.format_sources_list(results)

    assert "<h3>Sources</h3>" in html
    assert "<ul>" in html
    assert "Source 1" in html
    assert "https://example.com/1" in html


def test_format_sources_list_empty():
    """Test formatting empty sources list."""
    service = SearchService()

    html = service.format_sources_list([])

    assert html == ""
