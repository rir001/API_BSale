"""
Test suite for the HTTP layer.
Following TDD: tests first, then implementation.
"""
import pytest
from unittest.mock import Mock, patch, call
import requests
from bsale._http import BsaleHTTP, BsaleAuthError, BsaleNotFoundError, BsaleAPIError


class TestExceptionClasses:
    """Test that exception classes exist and have correct inheritance."""

    def test_bsale_auth_error_exists(self):
        """Test BsaleAuthError exception class exists."""
        err = BsaleAuthError("Unauthorized")
        assert isinstance(err, Exception)
        assert str(err) == "Unauthorized"

    def test_bsale_not_found_error_exists(self):
        """Test BsaleNotFoundError exception class exists."""
        err = BsaleNotFoundError("Not found")
        assert isinstance(err, Exception)
        assert str(err) == "Not found"

    def test_bsale_api_error_exists(self):
        """Test BsaleAPIError exception class exists."""
        err = BsaleAPIError("API Error")
        assert isinstance(err, Exception)
        assert str(err) == "API Error"


class TestBsaleHTTPInit:
    """Test BsaleHTTP initialization."""

    def test_bsale_http_init_with_token(self):
        """Test BsaleHTTP initializes with token."""
        token = "test_token_123"
        http = BsaleHTTP(token)
        assert http.token == token

    def test_bsale_http_sets_headers(self):
        """Test BsaleHTTP sets correct headers."""
        token = "test_token_123"
        http = BsaleHTTP(token)
        assert http.headers['access_token'] == token
        assert http.headers['Accept'] == 'application/json'

    def test_bsale_http_sets_base_url(self):
        """Test BsaleHTTP sets correct base URL."""
        http = BsaleHTTP("token")
        assert http.base_url == "https://api.bsale.cl/v1"


class TestBsaleHTTPPagination:
    """Test pagination functionality."""

    @patch('bsale._http.requests.get')
    def test_get_all_single_page(self, mock_get):
        """Test get_all with a single page (< 50 items)."""
        # Setup mock
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'items': [{'id': i} for i in range(25)]
        }
        mock_get.return_value = mock_response

        http = BsaleHTTP("token")
        result = http.get_all('/products')

        # Should have 25 items
        assert len(result) == 25
        assert result[0]['id'] == 0
        assert result[-1]['id'] == 24
        # Should only call once
        assert mock_get.call_count == 1

    @patch('bsale._http.requests.get')
    def test_get_all_multiple_pages(self, mock_get):
        """Test get_all with multiple pages (pagination)."""
        # Setup mock responses
        page1 = Mock()
        page1.status_code = 200
        page1.json.return_value = {
            'items': [{'id': i} for i in range(50)]
        }

        page2 = Mock()
        page2.status_code = 200
        page2.json.return_value = {
            'items': [{'id': i} for i in range(50, 100)]
        }

        page3 = Mock()
        page3.status_code = 200
        page3.json.return_value = {
            'items': [{'id': i} for i in range(100, 125)]
        }

        mock_get.side_effect = [page1, page2, page3]

        http = BsaleHTTP("token")
        result = http.get_all('/products')

        # Should have all 125 items
        assert len(result) == 125
        assert result[0]['id'] == 0
        assert result[49]['id'] == 49
        assert result[50]['id'] == 50
        assert result[124]['id'] == 124
        # Should call 3 times (stops when < 50 items)
        assert mock_get.call_count == 3

    @patch('bsale._http.requests.get')
    def test_get_all_with_params(self, mock_get):
        """Test get_all passes custom params."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {'items': []}
        mock_get.return_value = mock_response

        http = BsaleHTTP("token")
        http.get_all('/products', params={'status': 'active'})

        # Check that params were passed (offset and limit added)
        call_args = mock_get.call_args
        assert call_args[1]['params']['status'] == 'active'
        assert call_args[1]['params']['offset'] == 0
        assert call_args[1]['params']['limit'] == 50

    @patch('bsale._http.requests.get')
    def test_get_all_pagination_stop_condition(self, mock_get):
        """Test pagination stops at exactly 50 items."""
        page1 = Mock()
        page1.status_code = 200
        page1.json.return_value = {
            'items': [{'id': i} for i in range(50)]
        }

        page2 = Mock()
        page2.status_code = 200
        page2.json.return_value = {
            'items': [{'id': i} for i in range(50, 100)]
        }

        page3 = Mock()
        page3.status_code = 200
        page3.json.return_value = {
            'items': [{'id': i} for i in range(100, 150)]
        }

        page4 = Mock()
        page4.status_code = 200
        page4.json.return_value = {
            'items': []
        }

        mock_get.side_effect = [page1, page2, page3, page4]

        http = BsaleHTTP("token")
        result = http.get_all('/products')

        # Should have 150 items (stops when items < 50)
        assert len(result) == 150
        assert mock_get.call_count == 4

    @patch('bsale._http.requests.get')
    def test_get_all_missing_items_key(self, mock_get):
        """Test API response with missing 'items' key is handled as empty list."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {}
        mock_get.return_value = mock_response

        http = BsaleHTTP("token")
        result = http.get_all('/products')

        # Should gracefully handle missing 'items' key as empty list
        assert len(result) == 0
        assert result == []
        # Should only call once (stops when < 50 items)
        assert mock_get.call_count == 1


class TestBsaleHTTPRetryLogic:
    """Test retry logic for 429 and 5xx errors."""

    @patch('bsale._http.requests.get')
    @patch('bsale._http.time.sleep')
    def test_get_all_retry_429(self, mock_sleep, mock_get):
        """Test retries on 429 Too Many Requests."""
        fail1 = Mock()
        fail1.status_code = 429
        fail1.text = "Rate limited"

        fail2 = Mock()
        fail2.status_code = 429
        fail2.text = "Rate limited"

        success = Mock()
        success.status_code = 200
        success.json.return_value = {'items': [{'id': 1}]}

        mock_get.side_effect = [fail1, fail2, success]

        http = BsaleHTTP("token")
        result = http.get_all('/products')

        # Should succeed after retries
        assert len(result) == 1
        assert result[0]['id'] == 1
        # Should have made 3 attempts
        assert mock_get.call_count == 3
        # Should have slept with backoff: 1s, 2s
        assert mock_sleep.call_count == 2
        mock_sleep.assert_any_call(1)
        mock_sleep.assert_any_call(2)

    @patch('bsale._http.requests.get')
    @patch('bsale._http.time.sleep')
    def test_get_all_retry_500(self, mock_sleep, mock_get):
        """Test retries on 500 Internal Server Error."""
        fail1 = Mock()
        fail1.status_code = 500
        fail1.text = "Internal error"

        fail2 = Mock()
        fail2.status_code = 500
        fail2.text = "Internal error"

        success = Mock()
        success.status_code = 200
        success.json.return_value = {'items': [{'id': 1}]}

        mock_get.side_effect = [fail1, fail2, success]

        http = BsaleHTTP("token")
        result = http.get_all('/products')

        # Should succeed after retries
        assert len(result) == 1
        assert mock_get.call_count == 3
        mock_sleep.assert_any_call(1)
        mock_sleep.assert_any_call(2)

    @patch('bsale._http.requests.get')
    @patch('bsale._http.time.sleep')
    def test_get_all_retry_max_attempts(self, mock_sleep, mock_get):
        """Test fails after 3 retries."""
        fail = Mock()
        fail.status_code = 429
        fail.text = "Rate limited"

        mock_get.side_effect = [fail, fail, fail, fail]

        http = BsaleHTTP("token")

        with pytest.raises(BsaleAPIError):
            http.get_all('/products')

        # Should have made exactly 3 attempts
        assert mock_get.call_count == 3
        # Should have slept twice (1s, 2s, then 4s before giving up)
        assert mock_sleep.call_count == 2

    @patch('bsale._http.requests.get')
    @patch('bsale._http.time.sleep')
    def test_get_all_retry_backoff_sequence(self, mock_sleep, mock_get):
        """Test backoff sequence: 1s, 2s, 4s."""
        fail = Mock()
        fail.status_code = 503
        fail.text = "Service unavailable"

        mock_get.side_effect = [fail, fail, fail, fail]

        http = BsaleHTTP("token")

        with pytest.raises(BsaleAPIError):
            http.get_all('/products')

        # Check sleep calls: 1s, 2s (before 3rd attempt, then fail)
        calls = [call(1), call(2)]
        mock_sleep.assert_has_calls(calls)


class TestBsaleHTTPExceptionHandling:
    """Test exception handling for different HTTP status codes."""

    @patch('bsale._http.requests.get')
    def test_get_all_401_raises_auth_error(self, mock_get):
        """Test 401 raises BsaleAuthError immediately."""
        mock_response = Mock()
        mock_response.status_code = 401
        mock_response.text = "Unauthorized"
        mock_get.return_value = mock_response

        http = BsaleHTTP("invalid_token")

        with pytest.raises(BsaleAuthError):
            http.get_all('/products')

        # Should not retry, only one attempt
        assert mock_get.call_count == 1

    @patch('bsale._http.requests.get')
    def test_get_all_404_raises_not_found_error(self, mock_get):
        """Test 404 raises BsaleNotFoundError immediately."""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.text = "Endpoint not found"
        mock_get.return_value = mock_response

        http = BsaleHTTP("token")

        with pytest.raises(BsaleNotFoundError):
            http.get_all('/invalid_endpoint')

        # Should not retry, only one attempt
        assert mock_get.call_count == 1

    @patch('bsale._http.requests.get')
    def test_get_all_400_raises_api_error(self, mock_get):
        """Test 400 raises BsaleAPIError immediately."""
        mock_response = Mock()
        mock_response.status_code = 400
        mock_response.text = "Bad request"
        mock_get.return_value = mock_response

        http = BsaleHTTP("token")

        with pytest.raises(BsaleAPIError):
            http.get_all('/products')

        # Should not retry
        assert mock_get.call_count == 1

    @patch('bsale._http.requests.get')
    def test_get_all_403_raises_api_error(self, mock_get):
        """Test 403 raises BsaleAPIError immediately."""
        mock_response = Mock()
        mock_response.status_code = 403
        mock_response.text = "Forbidden"
        mock_get.return_value = mock_response

        http = BsaleHTTP("token")

        with pytest.raises(BsaleAPIError):
            http.get_all('/products')

        # Should not retry
        assert mock_get.call_count == 1

    @patch('bsale._http.requests.get')
    def test_get_all_connection_error_raises_api_error(self, mock_get):
        """Test connection errors raise BsaleAPIError."""
        mock_get.side_effect = requests.ConnectionError("Network error")

        http = BsaleHTTP("token")

        with pytest.raises(BsaleAPIError):
            http.get_all('/products')


class TestBsaleHTTPLogging:
    """Test logging behavior."""

    @patch('bsale._http.logger')
    @patch('bsale._http.requests.get')
    def test_logs_pagination_info(self, mock_get, mock_logger):
        """Test INFO logging for pagination."""
        page1 = Mock()
        page1.status_code = 200
        page1.json.return_value = {'items': [{'id': i} for i in range(50)]}

        page2 = Mock()
        page2.status_code = 200
        page2.json.return_value = {'items': [{'id': i} for i in range(50, 75)]}

        mock_get.side_effect = [page1, page2]

        http = BsaleHTTP("token")
        http.get_all('/products')

        # Should log pagination info
        assert mock_logger.info.called

    @patch('bsale._http.logger')
    @patch('bsale._http.requests.get')
    @patch('bsale._http.time.sleep')
    def test_logs_retry_warning(self, mock_sleep, mock_get, mock_logger):
        """Test WARNING logging for retries."""
        fail = Mock()
        fail.status_code = 429
        fail.text = "Rate limited"

        success = Mock()
        success.status_code = 200
        success.json.return_value = {'items': []}

        mock_get.side_effect = [fail, success]

        http = BsaleHTTP("token")
        http.get_all('/products')

        # Should log warning about retry
        assert mock_logger.warning.called


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
