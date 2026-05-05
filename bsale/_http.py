"""
HTTP utilities for Bsale API communication.

This module provides utilities for making HTTP requests to the Bsale API,
including exception classes and the BsaleHTTP client with pagination and retry logic.
"""
import logging
import time
import requests

logger = logging.getLogger(__name__)


class BsaleAuthError(Exception):
    """Raised when authentication fails (401 Unauthorized)."""
    pass


class BsaleNotFoundError(Exception):
    """Raised when resource not found (404)."""
    pass


class BsaleAPIError(Exception):
    """Raised for other API errors (4xx, 5xx, connection errors)."""
    pass


class BsaleHTTP:
    """
    HTTP client for Bsale API with pagination and retry logic.

    Attributes:
        token (str): API access token
        headers (dict): HTTP headers with authentication
        base_url (str): Base URL for Bsale API
    """

    def __init__(self, token: str):
        """
        Initialize BsaleHTTP client.

        Args:
            token (str): Bsale API access token
        """
        self.token = token
        self.base_url = "https://api.bsale.cl/v1"
        self.headers = {
            'access_token': token,
            'Accept': 'application/json'
        }

    def get_all(self, endpoint: str, params: dict = None) -> list:
        """
        Get all items from an endpoint with automatic pagination.

        Paginates automatically using offset + limit=50, retries on 429/5xx errors,
        and raises exceptions for auth/not found errors.

        Args:
            endpoint (str): API endpoint (e.g., '/products')
            params (dict, optional): Additional query parameters

        Returns:
            list: All items accumulated from all pages

        Raises:
            BsaleAuthError: On 401 Unauthorized
            BsaleNotFoundError: On 404 Not Found
            BsaleAPIError: On other 4xx, 5xx, or connection errors
        """
        if params is None:
            params = {}

        all_items = []
        offset = 0
        page_number = 1

        while True:
            # Build params for this request
            request_params = dict(params)
            request_params['offset'] = offset
            request_params['limit'] = 50

            # Make request with retry logic
            response = self._make_request(endpoint, request_params)

            # Parse response
            data = response.json()
            items = data.get('items', [])
            all_items.extend(items)

            logger.info(
                f"Fetched page {page_number} from {endpoint}: "
                f"{len(items)} items, total: {len(all_items)}"
            )

            # Stop pagination if we got fewer than 50 items
            if len(items) < 50:
                break

            offset += 50
            page_number += 1

        return all_items

    def _make_request(self, endpoint: str, params: dict) -> requests.Response:
        """
        Make HTTP GET request with retry logic.

        Retries on 429 (Too Many Requests) and 5xx errors up to 3 times
        with exponential backoff (1s, 2s, 4s).

        Args:
            endpoint (str): API endpoint
            params (dict): Query parameters

        Returns:
            requests.Response: Successful response

        Raises:
            BsaleAuthError: On 401 Unauthorized
            BsaleNotFoundError: On 404 Not Found
            BsaleAPIError: On other errors
        """
        # Ensure endpoint has .json extension
        if not endpoint.endswith('.json'):
            endpoint = f"{endpoint}.json"

        url = f"{self.base_url}{endpoint}"
        max_retries = 3
        backoff_times = [1, 2, 4]

        for attempt in range(max_retries):
            try:
                response = requests.get(
                    url,
                    headers=self.headers,
                    params=params,
                    timeout=30
                )

                # Handle auth error - no retry
                if response.status_code == 401:
                    raise BsaleAuthError(
                        f"Authentication failed: {response.text}"
                    )

                # Handle not found error - no retry
                if response.status_code == 404:
                    raise BsaleNotFoundError(
                        f"Endpoint not found: {response.text}"
                    )

                # Handle 5xx and 429 - retry
                if response.status_code in [429] or response.status_code >= 500:
                    if attempt < max_retries - 1:
                        sleep_time = backoff_times[attempt]
                        logger.warning(
                            f"Request failed with {response.status_code}, "
                            f"retrying in {sleep_time}s (attempt {attempt + 1}/{max_retries})"
                        )
                        time.sleep(sleep_time)
                        continue
                    else:
                        raise BsaleAPIError(
                            f"Request failed after {max_retries} attempts: "
                            f"{response.status_code} {response.text}"
                        )

                # Handle other 4xx errors - no retry
                if 400 <= response.status_code < 500:
                    raise BsaleAPIError(
                        f"Client error ({response.status_code}): {response.text}"
                    )

                # Success
                response.raise_for_status()
                return response

            except (requests.ConnectionError, requests.Timeout) as e:
                if attempt < max_retries - 1:
                    sleep_time = backoff_times[attempt]
                    logger.warning(
                        f"Connection error, retrying in {sleep_time}s: {e}"
                    )
                    time.sleep(sleep_time)
                    continue
                else:
                    raise BsaleAPIError(f"Connection error: {e}")
            except (BsaleAuthError, BsaleNotFoundError):
                # Don't retry auth/not found errors
                raise
            except BsaleAPIError:
                raise
