"""
Test suite for BsaleClient.get_fact_stock() using TDD approach.

Tests the get_fact_stock method for retrieving current stock snapshot.
"""
import pytest
import pandas as pd
import numpy as np
from unittest.mock import Mock, patch

from bsale.client import BsaleClient


class TestGetFactStock:
    """Test get_fact_stock method."""

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_returns_dataframe(self, mock_http_class):
        """Test that get_fact_stock returns a DataFrame."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http

        # Mock raw data from API
        mock_http.get_all.return_value = [
            {
                'id': 984,
                'quantity': 46.0,
                'quantityReserved': 0.0,
                'quantityAvailable': 46.0,
                'variant': {'href': 'https://...', 'id': 1016},
                'office': {'href': 'https://...', 'id': 1}
            }
        ]

        client = BsaleClient('test_token')
        result = client.get_fact_stock()

        assert isinstance(result, pd.DataFrame)
        assert len(result) == 1

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_calls_http_get_all_with_stocks_endpoint(self, mock_http_class):
        """Test that it calls _http.get_all('stocks')."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = []

        client = BsaleClient('test_token')
        client.get_fact_stock()

        mock_http.get_all.assert_called_once_with('/stocks')

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_column_names_present(self, mock_http_class):
        """Test that all required columns are present in result."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = [
            {
                'id': 984,
                'quantity': 46.0,
                'quantityReserved': 0.0,
                'quantityAvailable': 46.0,
                'variant': {'href': 'https://...', 'id': 1016},
                'office': {'href': 'https://...', 'id': 1}
            }
        ]

        client = BsaleClient('test_token')
        result = client.get_fact_stock()

        # Verify required columns are present
        required_columns = ['stock_id', 'qty_total', 'qty_reserved', 'qty_available', 'variant_id', 'office_id']
        for col in required_columns:
            assert col in result.columns, f"Column {col} missing from result"

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_renames_id_to_stock_id(self, mock_http_class):
        """Test that id column is renamed to stock_id."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = [
            {
                'id': 984,
                'quantity': 46.0,
                'quantityReserved': 0.0,
                'quantityAvailable': 46.0,
                'variant': {'href': 'https://...', 'id': 1016},
                'office': {'href': 'https://...', 'id': 1}
            }
        ]

        client = BsaleClient('test_token')
        result = client.get_fact_stock()

        assert 'stock_id' in result.columns
        assert 'id' not in result.columns
        assert result['stock_id'].iloc[0] == 984

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_renames_quantity_columns(self, mock_http_class):
        """Test that quantity columns are renamed correctly."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = [
            {
                'id': 984,
                'quantity': 46.0,
                'quantityReserved': 0.0,
                'quantityAvailable': 46.0,
                'variant': {'href': 'https://...', 'id': 1016},
                'office': {'href': 'https://...', 'id': 1}
            }
        ]

        client = BsaleClient('test_token')
        result = client.get_fact_stock()

        assert 'qty_total' in result.columns
        assert 'qty_reserved' in result.columns
        assert 'qty_available' in result.columns
        assert 'quantity' not in result.columns
        assert 'quantityReserved' not in result.columns
        assert 'quantityAvailable' not in result.columns

        assert result['qty_total'].iloc[0] == 46.0
        assert result['qty_reserved'].iloc[0] == 0.0
        assert result['qty_available'].iloc[0] == 46.0

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_extracts_hateoas_variant_id(self, mock_http_class):
        """Test that variant HATEOAS dict is extracted to int ID."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = [
            {
                'id': 984,
                'quantity': 46.0,
                'quantityReserved': 0.0,
                'quantityAvailable': 46.0,
                'variant': {'href': 'https://...', 'id': 1016},
                'office': {'href': 'https://...', 'id': 1}
            }
        ]

        client = BsaleClient('test_token')
        result = client.get_fact_stock()

        # variant_id should be int, not dict
        assert 'variant_id' in result.columns
        assert result['variant_id'].iloc[0] == 1016
        assert isinstance(result['variant_id'].iloc[0], (int, np.integer))

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_extracts_hateoas_office_id(self, mock_http_class):
        """Test that office HATEOAS dict is extracted to int ID."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = [
            {
                'id': 984,
                'quantity': 46.0,
                'quantityReserved': 0.0,
                'quantityAvailable': 46.0,
                'variant': {'href': 'https://...', 'id': 1016},
                'office': {'href': 'https://...', 'id': 1}
            }
        ]

        client = BsaleClient('test_token')
        result = client.get_fact_stock()

        # office_id should be int, not dict
        assert 'office_id' in result.columns
        assert result['office_id'].iloc[0] == 1
        assert isinstance(result['office_id'].iloc[0], (int, np.integer))

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_returns_all_rows_no_filtering(self, mock_http_class):
        """Test that all stock records are returned (no eligibility filter)."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = [
            {
                'id': 984,
                'quantity': 46.0,
                'quantityReserved': 0.0,
                'quantityAvailable': 46.0,
                'variant': {'href': 'https://...', 'id': 1016},
                'office': {'href': 'https://...', 'id': 1}
            },
            {
                'id': 985,
                'quantity': 100.0,
                'quantityReserved': 10.0,
                'quantityAvailable': 90.0,
                'variant': {'href': 'https://...', 'id': 2048},
                'office': {'href': 'https://...', 'id': 2}
            }
        ]

        client = BsaleClient('test_token')
        result = client.get_fact_stock()

        # All rows should be present (no filtering)
        assert len(result) == 2

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_handles_empty_response(self, mock_http_class):
        """Test that empty response returns empty DataFrame with correct columns."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = []

        client = BsaleClient('test_token')
        result = client.get_fact_stock()

        assert isinstance(result, pd.DataFrame)
        assert len(result) == 0
        # Should still have the correct columns
        required_columns = ['stock_id', 'qty_total', 'qty_reserved', 'qty_available', 'variant_id', 'office_id']
        for col in required_columns:
            assert col in result.columns

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_full_integration_with_example_data(self, mock_http_class):
        """Test the full method with example data matching specification."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = [
            {
                'id': 984,
                'quantity': 46.0,
                'quantityReserved': 0.0,
                'quantityAvailable': 46.0,
                'variant': {'href': 'https://api.bsale.io/v1/variants/1016.json', 'id': 1016},
                'office': {'href': 'https://api.bsale.io/v1/offices/1.json', 'id': 1}
            },
            {
                'id': 985,
                'quantity': 100.0,
                'quantityReserved': 10.0,
                'quantityAvailable': 90.0,
                'variant': {'href': 'https://api.bsale.io/v1/variants/2048.json', 'id': 2048},
                'office': {'href': 'https://api.bsale.io/v1/offices/2.json', 'id': 2}
            }
        ]

        client = BsaleClient('test_token')
        result = client.get_fact_stock()

        # Verify structure
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 2

        # Verify columns
        expected_columns = ['stock_id', 'qty_total', 'qty_reserved', 'qty_available', 'variant_id', 'office_id']
        assert list(result.columns) == expected_columns

        # Verify first row
        row1 = result.iloc[0]
        assert row1['stock_id'] == 984
        assert row1['qty_total'] == 46.0
        assert row1['qty_reserved'] == 0.0
        assert row1['qty_available'] == 46.0
        assert row1['variant_id'] == 1016
        assert row1['office_id'] == 1

        # Verify second row
        row2 = result.iloc[1]
        assert row2['stock_id'] == 985
        assert row2['qty_total'] == 100.0
        assert row2['qty_reserved'] == 10.0
        assert row2['qty_available'] == 90.0
        assert row2['variant_id'] == 2048
        assert row2['office_id'] == 2
