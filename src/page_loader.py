"""
Page loader module with retry mechanism and error handling.
"""

import logging
import time
from typing import Optional

import requests
from requests.exceptions import RequestException

logger = logging.getLogger(__name__)

DEFAULT_RETRY_COUNT = 3
DEFAULT_RETRY_DELAY = 1.0
RETRY_STATUS_CODES = {429, 503}


class PageLoaderError(Exception):
    """Base exception for page loader errors."""
    pass


class RetryExhaustedError(PageLoaderError):
    """Raised when all retry attempts have been exhausted."""
    pass


class RateLimitError(PageLoaderError):
    """Raised when rate limit (429) is encountered."""
    pass


class ServiceUnavailableError(PageLoaderError):
    """Raised when service is unavailable (503)."""
    pass


def get_page(
    url: str,
    params: Optional[dict] = None,
    proxies: Optional[dict] = None,
    timeout: float = 30.0,
    retry_count: int = DEFAULT_RETRY_COUNT,
    retry_delay: float = DEFAULT_RETRY_DELAY,
    headers: Optional[dict] = None,
) -> requests.Response:
    """
    Fetch a page with retry mechanism and proper error handling.

    Args:
        url: The URL to fetch.
        params: Optional query parameters for the request.
        proxies: Optional proxy configuration dict.
        timeout: Request timeout in seconds.
        retry_count: Number of retry attempts (default: 3).
        retry_delay: Base delay between retries in seconds (default: 1.0).
        headers: Optional HTTP headers for the request.

    Returns:
        requests.Response object on success.

    Raises:
        RetryExhaustedError: When all retry attempts have been exhausted.
        RateLimitError: When rate limit (429) is hit after all retries.
        ServiceUnavailableError: When service is unavailable (503) after all retries.
        PageLoaderError: For other request failures.
    """
    last_exception: Optional[Exception] = None
    last_response: Optional[requests.Response] = None

    for attempt in range(1, retry_count + 1):
        logger.info(
            "Requesting URL: %s (attempt %d/%d)",
            url,
            attempt,
            retry_count,
        )

        try:
            response = requests.get(
                url,
                params=params,
                proxies=proxies,
                timeout=timeout,
                headers=headers,
            )

            logger.debug(
                "Received response: status=%d, url=%s",
                response.status_code,
                response.url,
            )

            if response.status_code in RETRY_STATUS_CODES:
                last_response = response
                delay = _calculate_delay(response, attempt, retry_delay)

                if response.status_code == 429:
                    logger.warning(
                        "Rate limit hit (429) on attempt %d/%d, retrying in %.2fs",
                        attempt,
                        retry_count,
                        delay,
                    )
                elif response.status_code == 503:
                    logger.warning(
                        "Service unavailable (503) on attempt %d/%d, retrying in %.2fs",
                        attempt,
                        retry_count,
                        delay,
                    )

                if attempt < retry_count:
                    time.sleep(delay)
                    continue
                else:
                    break

            response.raise_for_status()
            logger.info("Successfully fetched URL: %s", url)
            return response

        except RequestException as e:
            last_exception = e
            logger.error(
                "Request failed on attempt %d/%d: %s",
                attempt,
                retry_count,
                str(e),
            )

            if attempt < retry_count:
                delay = retry_delay * (2 ** (attempt - 1))
                logger.info("Retrying in %.2fs...", delay)
                time.sleep(delay)

    if last_response is not None:
        if last_response.status_code == 429:
            raise RateLimitError(
                f"Rate limit exceeded after {retry_count} attempts for URL: {url}"
            )
        elif last_response.status_code == 503:
            raise ServiceUnavailableError(
                f"Service unavailable after {retry_count} attempts for URL: {url}"
            )

    if last_exception is not None:
        raise RetryExhaustedError(
            f"All {retry_count} retry attempts exhausted for URL: {url}"
        ) from last_exception

    raise PageLoaderError(f"Unexpected error fetching URL: {url}")


def _calculate_delay(
    response: requests.Response,
    attempt: int,
    base_delay: float,
) -> float:
    """
    Calculate retry delay based on response headers or exponential backoff.

    Args:
        response: The response object to check for Retry-After header.
        attempt: Current attempt number.
        base_delay: Base delay in seconds.

    Returns:
        Delay in seconds before next retry.
    """
    retry_after = response.headers.get("Retry-After")

    if retry_after is not None:
        try:
            return float(retry_after)
        except ValueError:
            pass

    return base_delay * (2 ** (attempt - 1))
