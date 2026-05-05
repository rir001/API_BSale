"""
Test suite for the bsale module structure.
Following TDD: tests first, then implementation.
"""
import os
import pytest
from dotenv import load_dotenv


def test_bsale_module_structure():
    """Test that the bsale module structure is properly set up."""
    import bsale
    assert hasattr(bsale, 'BsaleClient'), "BsaleClient should be exported from bsale module"


def test_bsale_client_import():
    """Test that BsaleClient can be imported directly from bsale."""
    from bsale import BsaleClient
    assert BsaleClient is not None


def test_bsale_client_init_with_env_token():
    """Test that BsaleClient loads token from .env file."""
    # Make sure we're in the right directory
    load_dotenv()
    token_from_env = os.getenv('BSALE_ACCESS_TOKEN')

    from bsale import BsaleClient
    client = BsaleClient()

    assert client.token is not None, "Token should be loaded from .env"
    assert client.token == token_from_env, f"Token should match .env value"
    assert len(client.token) > 0, "Token should not be empty"


def test_bsale_client_init_with_explicit_token():
    """Test that BsaleClient accepts an explicit token."""
    from bsale import BsaleClient
    explicit_token = "test_token_12345"
    client = BsaleClient(token=explicit_token)

    assert client.token == explicit_token, "Should use explicit token over env"


def test_bsale_client_init_empty_token_raises_error():
    """Test that BsaleClient raises error if explicitly passed an empty token."""
    from bsale import BsaleClient

    with pytest.raises(ValueError):
        BsaleClient(token="")


def test_bsale_client_has_stub_methods():
    """Test that BsaleClient has all required stub methods."""
    from bsale import BsaleClient
    client = BsaleClient()

    required_methods = [
        'get_dim_products',
        'get_dim_variants',
        'get_dim_offices',
        'get_dim_document_types',
        'get_fact_stock',
        'get_fact_sales',
    ]

    for method_name in required_methods:
        assert hasattr(client, method_name), f"BsaleClient should have {method_name} method"
        method = getattr(client, method_name)
        assert callable(method), f"{method_name} should be callable"


def test_bsale_client_get_fact_sales_signature():
    """Test that get_fact_sales accepts start_date and end_date parameters."""
    from bsale import BsaleClient
    import inspect

    client = BsaleClient()
    sig = inspect.signature(client.get_fact_sales)
    params = list(sig.parameters.keys())

    assert 'start_date' in params, "get_fact_sales should have start_date parameter"
    assert 'end_date' in params, "get_fact_sales should have end_date parameter"


def test_empty_http_module_exists():
    """Test that _http.py module exists."""
    import bsale._http
    assert bsale._http is not None


def test_empty_etl_module_exists():
    """Test that _etl.py module exists."""
    import bsale._etl
    assert bsale._etl is not None


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
