"""
Test suite for BsaleClient dimension methods using TDD approach.

Tests the four dimension methods: get_dim_products, get_dim_variants,
get_dim_offices, get_dim_document_types.
"""
import pytest
import pandas as pd
import numpy as np
from unittest.mock import Mock, patch, MagicMock

from bsale.client import BsaleClient


class TestGetDimProducts:
    """Test get_dim_products method."""

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_returns_dataframe(self, mock_http_class):
        """Test that get_dim_products returns a DataFrame."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http

        # Mock raw data from API
        mock_http.get_all.return_value = [
            {
                'id': 1,
                'name': 'Product A',
                'state': 0,
                'stockControl': 1,
                'product_type': {'href': 'https://...', 'id': 10}
            }
        ]

        client = BsaleClient('test_token')
        result = client.get_dim_products()

        assert isinstance(result, pd.DataFrame)
        assert len(result) == 1

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_calls_http_get_all_with_products_endpoint(self, mock_http_class):
        """Test that it calls _http.get_all('products')."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = []

        client = BsaleClient('test_token')
        client.get_dim_products()

        mock_http.get_all.assert_called_once_with('/products')

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_renames_columns(self, mock_http_class):
        """Test that columns are renamed correctly."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = [
            {
                'id': 1,
                'name': 'Product A',
                'state': 0,
                'stockControl': 1,
            }
        ]

        client = BsaleClient('test_token')
        result = client.get_dim_products()

        # Verify column renames
        assert 'product_id' in result.columns
        assert 'product_name' in result.columns
        assert 'product_state' in result.columns
        assert 'stock_control' in result.columns

        # Verify old names are gone
        assert 'id' not in result.columns
        assert 'name' not in result.columns
        assert 'state' not in result.columns
        assert 'stockControl' not in result.columns

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_applies_eligibility_filter(self, mock_http_class):
        """Test that eligibility filter (state==0 AND stockControl==1) is applied."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = [
            {'id': 1, 'name': 'Product A', 'state': 0, 'stockControl': 1},
            {'id': 2, 'name': 'Product B', 'state': 1, 'stockControl': 1},  # state != 0
            {'id': 3, 'name': 'Product C', 'state': 0, 'stockControl': 0},  # stockControl != 1
        ]

        client = BsaleClient('test_token')
        result = client.get_dim_products()

        # Only Product A should be in the result
        assert len(result) == 1
        assert result['product_id'].iloc[0] == 1

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_extracts_hateoas_product_type(self, mock_http_class):
        """Test that HATEOAS product_type.id is extracted."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = [
            {
                'id': 1,
                'name': 'Product A',
                'state': 0,
                'stockControl': 1,
                'product_type': {'href': 'https://api.bsale.cl/v1/product-types/10', 'id': 10}
            }
        ]

        client = BsaleClient('test_token')
        result = client.get_dim_products()

        # product_type should be extracted as integer 10
        assert 'product_type' in result.columns
        assert result['product_type'].iloc[0] == 10

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_handles_missing_hateoas(self, mock_http_class):
        """Test handling of missing HATEOAS structures."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = [
            {
                'id': 1,
                'name': 'Product A',
                'state': 0,
                'stockControl': 1,
                'product_type': None
            }
        ]

        client = BsaleClient('test_token')
        result = client.get_dim_products()

        assert len(result) == 1
        assert pd.isna(result['product_type'].iloc[0])

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_handles_empty_response(self, mock_http_class):
        """Test handling of empty API response."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = []

        client = BsaleClient('test_token')
        result = client.get_dim_products()

        assert isinstance(result, pd.DataFrame)
        assert len(result) == 0


class TestGetDimVariants:
    """Test get_dim_variants method."""

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_returns_dataframe(self, mock_http_class):
        """Test that get_dim_variants returns a DataFrame."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = [
            {
                'id': 1,
                'code': 'SKU-001',
                'barCode': '1234567890',
                'description': 'Variant A',
                'state': 0,
                'product': {'href': 'https://...', 'id': 100}
            }
        ]

        client = BsaleClient('test_token')
        result = client.get_dim_variants()

        assert isinstance(result, pd.DataFrame)
        assert len(result) == 1

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_calls_http_get_all_with_variants_endpoint(self, mock_http_class):
        """Test that it calls _http.get_all('variants')."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = []

        client = BsaleClient('test_token')
        client.get_dim_variants()

        mock_http.get_all.assert_called_once_with('/variants')

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_renames_columns(self, mock_http_class):
        """Test that columns are renamed correctly."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = [
            {
                'id': 1,
                'code': 'SKU-001',
                'barCode': '1234567890',
                'description': 'Variant A',
                'state': 0,
                'product': {'id': 100}
            }
        ]

        client = BsaleClient('test_token')
        result = client.get_dim_variants()

        # Verify column renames
        assert 'variant_id' in result.columns
        assert 'sku_code' in result.columns
        assert 'bar_code' in result.columns
        assert 'variant_desc' in result.columns
        assert 'variant_state' in result.columns
        assert 'product_id' in result.columns

        # Verify old names are gone
        assert 'id' not in result.columns
        assert 'code' not in result.columns
        assert 'barCode' not in result.columns
        assert 'description' not in result.columns

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_applies_eligibility_filter(self, mock_http_class):
        """Test that eligibility filter (state==0) is applied."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = [
            {'id': 1, 'code': 'SKU-001', 'state': 0, 'product': {'id': 100}},
            {'id': 2, 'code': 'SKU-002', 'state': 1, 'product': {'id': 100}},  # state != 0
        ]

        client = BsaleClient('test_token')
        result = client.get_dim_variants()

        # Only variant 1 should be in the result
        assert len(result) == 1
        assert result['variant_id'].iloc[0] == 1

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_extracts_hateoas_product_field(self, mock_http_class):
        """Test that HATEOAS product.id is extracted."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = [
            {
                'id': 1,
                'code': 'SKU-001',
                'state': 0,
                'product': {'href': 'https://api.bsale.cl/v1/products/100', 'id': 100}
            }
        ]

        client = BsaleClient('test_token')
        result = client.get_dim_variants()

        # product_id should be extracted as integer 100
        assert 'product_id' in result.columns
        assert result['product_id'].iloc[0] == 100

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_handles_empty_response(self, mock_http_class):
        """Test handling of empty API response."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = []

        client = BsaleClient('test_token')
        result = client.get_dim_variants()

        assert isinstance(result, pd.DataFrame)
        assert len(result) == 0


class TestGetDimOffices:
    """Test get_dim_offices method."""

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_returns_dataframe(self, mock_http_class):
        """Test that get_dim_offices returns a DataFrame."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = [
            {
                'id': 1,
                'name': 'Office A',
                'state': 0,
                'isVirtual': 0
            }
        ]

        client = BsaleClient('test_token')
        result = client.get_dim_offices()

        assert isinstance(result, pd.DataFrame)
        assert len(result) == 1

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_calls_http_get_all_with_offices_endpoint(self, mock_http_class):
        """Test that it calls _http.get_all('offices')."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = []

        client = BsaleClient('test_token')
        client.get_dim_offices()

        mock_http.get_all.assert_called_once_with('/offices')

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_renames_columns(self, mock_http_class):
        """Test that columns are renamed correctly."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = [
            {
                'id': 1,
                'name': 'Office A',
                'state': 0,
                'isVirtual': 0
            }
        ]

        client = BsaleClient('test_token')
        result = client.get_dim_offices()

        # Verify column renames
        assert 'office_id' in result.columns
        assert 'office_name' in result.columns
        assert 'is_virtual' in result.columns

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_applies_eligibility_filter(self, mock_http_class):
        """Test that eligibility filter (state==0) is applied."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = [
            {'id': 1, 'name': 'Office A', 'state': 0, 'isVirtual': 0},
            {'id': 2, 'name': 'Office B', 'state': 1, 'isVirtual': 0},  # state != 0
        ]

        client = BsaleClient('test_token')
        result = client.get_dim_offices()

        # Only office 1 should be in the result
        assert len(result) == 1
        assert result['office_id'].iloc[0] == 1

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_handles_empty_response(self, mock_http_class):
        """Test handling of empty API response."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = []

        client = BsaleClient('test_token')
        result = client.get_dim_offices()

        assert isinstance(result, pd.DataFrame)
        assert len(result) == 0


class TestGetDimDocumentTypes:
    """Test get_dim_document_types method."""

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_returns_dataframe(self, mock_http_class):
        """Test that get_dim_document_types returns a DataFrame."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = [
            {
                'id': 1,
                'name': 'Invoice',
                'state': 0,
                'isCreditNote': 0,
                'isSalesNote': 0,
                'isExempt': 0
            }
        ]

        client = BsaleClient('test_token')
        result = client.get_dim_document_types()

        assert isinstance(result, pd.DataFrame)
        assert len(result) == 1

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_calls_http_get_all_with_document_types_endpoint(self, mock_http_class):
        """Test that it calls _http.get_all('document_types')."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = []

        client = BsaleClient('test_token')
        client.get_dim_document_types()

        mock_http.get_all.assert_called_once_with('/document_types')

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_renames_columns(self, mock_http_class):
        """Test that columns are renamed correctly."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = [
            {
                'id': 1,
                'name': 'Invoice',
                'state': 0,
                'isCreditNote': 0,
                'isSalesNote': 0,
                'isExempt': 0
            }
        ]

        client = BsaleClient('test_token')
        result = client.get_dim_document_types()

        # Verify column renames
        assert 'doc_type_id' in result.columns
        assert 'doc_type_name' in result.columns
        assert 'is_credit_note' in result.columns
        assert 'is_sales_note' in result.columns
        assert 'is_exempt' in result.columns

        # Verify old names are gone
        assert 'id' not in result.columns
        assert 'name' not in result.columns
        assert 'isCreditNote' not in result.columns

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_applies_eligibility_filter(self, mock_http_class):
        """Test that eligibility filter (state==0) is applied."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = [
            {'id': 1, 'name': 'Invoice', 'state': 0},
            {'id': 2, 'name': 'CreditNote', 'state': 1},  # state != 0
        ]

        client = BsaleClient('test_token')
        result = client.get_dim_document_types()

        # Only document type 1 should be in the result
        assert len(result) == 1
        assert result['doc_type_id'].iloc[0] == 1

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_handles_empty_response(self, mock_http_class):
        """Test handling of empty API response."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = []

        client = BsaleClient('test_token')
        result = client.get_dim_document_types()

        assert isinstance(result, pd.DataFrame)
        assert len(result) == 0


class TestClientIntegration:
    """Integration tests for all dimension methods."""

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_all_dimension_methods_callable(self, mock_http_class):
        """Test that all four dimension methods can be called without errors."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = []

        client = BsaleClient('test_token')

        # All methods should return DataFrames
        assert isinstance(client.get_dim_products(), pd.DataFrame)
        assert isinstance(client.get_dim_variants(), pd.DataFrame)
        assert isinstance(client.get_dim_offices(), pd.DataFrame)
        assert isinstance(client.get_dim_document_types(), pd.DataFrame)

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_http_client_initialized_in_constructor(self, mock_http_class):
        """Test that BsaleHTTP is initialized with token in __init__."""
        client = BsaleClient('test_token')

        # Verify BsaleHTTP was called with the token
        mock_http_class.assert_called_once_with('test_token')
        assert hasattr(client, '_http')


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
