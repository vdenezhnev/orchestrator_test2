"""
Tests for the page_loader module.
"""

import time
from unittest.mock import Mock, patch

import pytest
import requests

from src.page_loader import (
    DEFAULT_RETRY_COUNT,
    PageLoaderError,
    RateLimitError,
    RetryExhaustedError,
    ServiceUnavailableError,
    get_page,
)


class TestGetPageSuccess:
    """Tests for successful page fetching."""

    @patch("src.page_loader.requests.get")
    def test_successful_request(self, mock_get):
        """Test successful request returns response."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.url = "https://example.com"
        mock_get.return_value = mock_response

        result = get_page("https://example.com")

        assert result == mock_response
        mock_get.assert_called_once()

    @patch("src.page_loader.requests.get")
    def test_request_with_params(self, mock_get):
        """Test request with query parameters."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.url = "https://example.com?key=value"
        mock_get.return_value = mock_response

        params = {"key": "value"}
        result = get_page("https://example.com", params=params)

        assert result == mock_response
        mock_get.assert_called_once_with(
            "https://example.com",
            params=params,
            proxies=None,
            timeout=30.0,
            headers=None,
        )

    @patch("src.page_loader.requests.get")
    def test_request_with_proxies(self, mock_get):
        """Test request with proxy configuration."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.url = "https://example.com"
        mock_get.return_value = mock_response

        proxies = {"http": "http://proxy:8080", "https": "https://proxy:8080"}
        result = get_page("https://example.com", proxies=proxies)

        assert result == mock_response
        mock_get.assert_called_once_with(
            "https://example.com",
            params=None,
            proxies=proxies,
            timeout=30.0,
            headers=None,
        )

    @patch("src.page_loader.requests.get")
    def test_request_with_headers(self, mock_get):
        """Test request with custom headers."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.url = "https://example.com"
        mock_get.return_value = mock_response

        headers = {"User-Agent": "CustomAgent/1.0"}
        result = get_page("https://example.com", headers=headers)

        assert result == mock_response
        mock_get.assert_called_once_with(
            "https://example.com",
            params=None,
            proxies=None,
            timeout=30.0,
            headers=headers,
        )


class TestGetPageRetry:
    """Tests for retry mechanism."""

    @patch("src.page_loader.time.sleep")
    @patch("src.page_loader.requests.get")
    def test_retry_on_connection_error(self, mock_get, mock_sleep):
        """Test retry on connection error."""
        mock_get.side_effect = [
            requests.exceptions.ConnectionError("Connection failed"),
            requests.exceptions.ConnectionError("Connection failed"),
            Mock(status_code=200, url="https://example.com"),
        ]

        result = get_page("https://example.com")

        assert result.status_code == 200
        assert mock_get.call_count == 3

    @patch("src.page_loader.time.sleep")
    @patch("src.page_loader.requests.get")
    def test_retry_exhausted(self, mock_get, mock_sleep):
        """Test exception when all retries are exhausted."""
        mock_get.side_effect = requests.exceptions.ConnectionError(
            "Connection failed"
        )

        with pytest.raises(RetryExhaustedError) as exc_info:
            get_page("https://example.com")

        assert "All 3 retry attempts exhausted" in str(exc_info.value)
        assert mock_get.call_count == DEFAULT_RETRY_COUNT


class TestGetPageStatusCodes:
    """Tests for specific status code handling."""

    @patch("src.page_loader.time.sleep")
    @patch("src.page_loader.requests.get")
    def test_rate_limit_429_retry_and_fail(self, mock_get, mock_sleep):
        """Test 429 rate limit triggers retry and raises on exhaustion."""
        mock_response = Mock()
        mock_response.status_code = 429
        mock_response.url = "https://example.com"
        mock_response.headers = {}
        mock_get.return_value = mock_response

        with pytest.raises(RateLimitError) as exc_info:
            get_page("https://example.com")

        assert "Rate limit exceeded" in str(exc_info.value)
        assert mock_get.call_count == DEFAULT_RETRY_COUNT

    @patch("src.page_loader.time.sleep")
    @patch("src.page_loader.requests.get")
    def test_service_unavailable_503_retry_and_fail(self, mock_get, mock_sleep):
        """Test 503 service unavailable triggers retry and raises on exhaustion."""
        mock_response = Mock()
        mock_response.status_code = 503
        mock_response.url = "https://example.com"
        mock_response.headers = {}
        mock_get.return_value = mock_response

        with pytest.raises(ServiceUnavailableError) as exc_info:
            get_page("https://example.com")

        assert "Service unavailable" in str(exc_info.value)
        assert mock_get.call_count == DEFAULT_RETRY_COUNT

    @patch("src.page_loader.time.sleep")
    @patch("src.page_loader.requests.get")
    def test_429_recovery_on_retry(self, mock_get, mock_sleep):
        """Test successful recovery after 429 on retry."""
        mock_429_response = Mock()
        mock_429_response.status_code = 429
        mock_429_response.url = "https://example.com"
        mock_429_response.headers = {}

        mock_success_response = Mock()
        mock_success_response.status_code = 200
        mock_success_response.url = "https://example.com"

        mock_get.side_effect = [mock_429_response, mock_success_response]

        result = get_page("https://example.com")

        assert result.status_code == 200
        assert mock_get.call_count == 2

    @patch("src.page_loader.time.sleep")
    @patch("src.page_loader.requests.get")
    def test_503_recovery_on_retry(self, mock_get, mock_sleep):
        """Test successful recovery after 503 on retry."""
        mock_503_response = Mock()
        mock_503_response.status_code = 503
        mock_503_response.url = "https://example.com"
        mock_503_response.headers = {}

        mock_success_response = Mock()
        mock_success_response.status_code = 200
        mock_success_response.url = "https://example.com"

        mock_get.side_effect = [mock_503_response, mock_success_response]

        result = get_page("https://example.com")

        assert result.status_code == 200
        assert mock_get.call_count == 2

    @patch("src.page_loader.time.sleep")
    @patch("src.page_loader.requests.get")
    def test_retry_after_header_respected(self, mock_get, mock_sleep):
        """Test Retry-After header is respected for delay calculation."""
        mock_429_response = Mock()
        mock_429_response.status_code = 429
        mock_429_response.url = "https://example.com"
        mock_429_response.headers = {"Retry-After": "5"}

        mock_success_response = Mock()
        mock_success_response.status_code = 200
        mock_success_response.url = "https://example.com"

        mock_get.side_effect = [mock_429_response, mock_success_response]

        result = get_page("https://example.com")

        assert result.status_code == 200
        mock_sleep.assert_called_with(5.0)


class TestGetPageCustomRetrySettings:
    """Tests for custom retry settings."""

    @patch("src.page_loader.time.sleep")
    @patch("src.page_loader.requests.get")
    def test_custom_retry_count(self, mock_get, mock_sleep):
        """Test custom retry count is respected."""
        mock_get.side_effect = requests.exceptions.ConnectionError(
            "Connection failed"
        )

        with pytest.raises(RetryExhaustedError):
            get_page("https://example.com", retry_count=5)

        assert mock_get.call_count == 5

    @patch("src.page_loader.time.sleep")
    @patch("src.page_loader.requests.get")
    def test_custom_timeout(self, mock_get, mock_sleep):
        """Test custom timeout is passed to requests."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.url = "https://example.com"
        mock_get.return_value = mock_response

        get_page("https://example.com", timeout=60.0)

        mock_get.assert_called_once_with(
            "https://example.com",
            params=None,
            proxies=None,
            timeout=60.0,
            headers=None,
        )
