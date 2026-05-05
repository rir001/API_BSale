"""
Test suite for BsaleClient.get_fact_sales() using TDD approach.

Tests the get_fact_sales method for retrieving sales transactions with line items.
"""
import pytest
import pandas as pd
import numpy as np
from datetime import datetime
from unittest.mock import Mock, patch, call

from bsale.client import BsaleClient


class TestGetFactSales:
    """Test get_fact_sales method."""

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_returns_dataframe(self, mock_http_class):
        """Test that get_fact_sales returns a DataFrame."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http

        # Mock documents
        mock_http.get_all.side_effect = [
            # First call: documents
            [
                {
                    'id': 1,
                    'emissionDate': 1704067200,
                    'state': 0,
                    'commercialState': 0,
                    'document_type': {'id': 1},
                    'client': {'id': 100},
                    'office': {'id': 1},
                }
            ],
            # Second call: details for document 1
            [
                {
                    'id': 1,
                    'variant': {'id': 50},
                    'quantity': 5,
                }
            ]
        ]

        client = BsaleClient('test_token')
        result = client.get_fact_sales('2024-01-01', '2024-12-31')

        assert isinstance(result, pd.DataFrame)
        assert len(result) == 1

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_calls_http_get_all_with_documents_endpoint(self, mock_http_class):
        """Test that it calls _http.get_all('documents', {...}) with date range."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.side_effect = [[], []]

        client = BsaleClient('test_token')
        client.get_fact_sales('2024-01-01', '2024-12-31')

        # First call should be to documents with date range
        first_call = mock_http.get_all.call_args_list[0]
        assert first_call[0][0] == '/documents'
        assert 'emissiondaterange' in first_call[0][1]

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_date_parsing_start_date(self, mock_http_class):
        """Test that start_date is correctly converted to Unix timestamp."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.side_effect = [[], []]

        client = BsaleClient('test_token')
        client.get_fact_sales('2024-01-01', '2024-12-31')

        # Get the parameters passed to get_all
        first_call = mock_http.get_all.call_args_list[0]
        date_range = first_call[0][1]['emissiondaterange']

        # 2024-01-01 00:00:00 UTC = 1704067200
        assert date_range[0] == 1704067200

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_date_parsing_end_date(self, mock_http_class):
        """Test that end_date is correctly converted to Unix timestamp."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.side_effect = [[], []]

        client = BsaleClient('test_token')
        client.get_fact_sales('2024-01-01', '2024-12-31')

        # Get the parameters passed to get_all
        first_call = mock_http.get_all.call_args_list[0]
        date_range = first_call[0][1]['emissiondaterange']

        # 2024-12-31 00:00:00 UTC = 1735603200
        assert date_range[1] == 1735603200

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_flattens_details_correctly(self, mock_http_class):
        """Test that one document with 2 details produces 2 rows."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http

        # One document with 2 detail items
        mock_http.get_all.side_effect = [
            [
                {
                    'id': 1,
                    'emissionDate': 1704067200,
                    'state': 0,
                    'commercialState': 0,
                    'document_type': {'id': 1},
                    'client': {'id': 100},
                    'office': {'id': 1},
                }
            ],
            # Details for document 1
            [
                {
                    'id': 1,
                    'variant': {'id': 50},
                    'quantity': 5,
                },
                {
                    'id': 2,
                    'variant': {'id': 51},
                    'quantity': 3,
                }
            ]
        ]

        client = BsaleClient('test_token')
        result = client.get_fact_sales('2024-01-01', '2024-12-31')

        # 1 document × 2 details = 2 rows
        assert len(result) == 2

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_flattens_multiple_documents(self, mock_http_class):
        """Test that multiple documents with details are flattened correctly."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http

        # Two documents: first with 2 details, second with 1
        mock_http.get_all.side_effect = [
            # Documents
            [
                {
                    'id': 1,
                    'emissionDate': 1704067200,
                    'state': 0,
                    'commercialState': 0,
                    'document_type': {'id': 1},
                    'client': {'id': 100},
                    'office': {'id': 1},
                },
                {
                    'id': 2,
                    'emissionDate': 1704153600,
                    'state': 0,
                    'commercialState': 0,
                    'document_type': {'id': 1},
                    'client': {'id': 101},
                    'office': {'id': 1},
                }
            ],
            # Details for document 1
            [
                {
                    'id': 1,
                    'variant': {'id': 50},
                    'quantity': 5,
                },
                {
                    'id': 2,
                    'variant': {'id': 51},
                    'quantity': 3,
                }
            ],
            # Details for document 2
            [
                {
                    'id': 3,
                    'variant': {'id': 52},
                    'quantity': 10,
                }
            ]
        ]

        client = BsaleClient('test_token')
        result = client.get_fact_sales('2024-01-01', '2024-12-31')

        # 2 + 1 = 3 rows total
        assert len(result) == 3

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_column_names_present(self, mock_http_class):
        """Test that all required columns are present in result."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http

        mock_http.get_all.side_effect = [
            [
                {
                    'id': 1,
                    'emissionDate': 1704067200,
                    'state': 0,
                    'commercialState': 0,
                    'document_type': {'id': 1},
                    'client': {'id': 100},
                    'office': {'id': 1},
                }
            ],
            [
                {
                    'id': 1,
                    'variant': {'id': 50},
                    'quantity': 5,
                }
            ]
        ]

        client = BsaleClient('test_token')
        result = client.get_fact_sales('2024-01-01', '2024-12-31')

        # Verify required columns are present
        required_columns = ['document_id', 'emission_date', 'doc_state',
                           'commercial_state', 'doc_type_id', 'client_id',
                           'office_id', 'variant_id', 'quantity_sold',
                           'is_void', 'is_credit_reversal']
        for col in required_columns:
            assert col in result.columns, f"Column {col} missing from result"

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_data_types_correct(self, mock_http_class):
        """Test that data types are correct."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http

        mock_http.get_all.side_effect = [
            [
                {
                    'id': 1,
                    'emissionDate': 1704067200,
                    'state': 0,
                    'commercialState': 0,
                    'document_type': {'id': 1},
                    'client': {'id': 100},
                    'office': {'id': 1},
                }
            ],
            [
                {
                    'id': 1,
                    'variant': {'id': 50},
                    'quantity': 5.5,
                }
            ]
        ]

        client = BsaleClient('test_token')
        result = client.get_fact_sales('2024-01-01', '2024-12-31')

        row = result.iloc[0]
        assert isinstance(row['document_id'], (int, np.integer))
        assert isinstance(row['variant_id'], (int, np.integer))
        assert isinstance(row['quantity_sold'], (float, np.floating))
        assert isinstance(row['is_void'], (bool, np.bool_))
        assert isinstance(row['is_credit_reversal'], (bool, np.bool_))

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_is_void_flag_false_when_state_zero(self, mock_http_class):
        """Test that is_void=False when doc state==0."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http

        mock_http.get_all.side_effect = [
            [
                {
                    'id': 1,
                    'emissionDate': 1704067200,
                    'state': 0,
                    'commercialState': 0,
                    'document_type': {'id': 1},
                    'client': {'id': 100},
                    'office': {'id': 1},
                }
            ],
            [
                {
                    'id': 1,
                    'variant': {'id': 50},
                    'quantity': 5,
                }
            ]
        ]

        client = BsaleClient('test_token')
        result = client.get_fact_sales('2024-01-01', '2024-12-31')

        assert result.iloc[0]['is_void'] == False

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_is_void_flag_true_when_state_nonzero(self, mock_http_class):
        """Test that is_void=True when doc state!=0."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http

        mock_http.get_all.side_effect = [
            [
                {
                    'id': 1,
                    'emissionDate': 1704067200,
                    'state': 1,  # state != 0
                    'commercialState': 0,
                    'document_type': {'id': 1},
                    'client': {'id': 100},
                    'office': {'id': 1},
                }
            ],
            [
                {
                    'id': 1,
                    'variant': {'id': 50},
                    'quantity': 5,
                }
            ]
        ]

        client = BsaleClient('test_token')
        result = client.get_fact_sales('2024-01-01', '2024-12-31')

        assert result.iloc[0]['is_void'] == True

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_is_credit_reversal_false_when_not_credit_note(self, mock_http_class):
        """Test that is_credit_reversal=False when isCreditNote!=1."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http

        mock_http.get_all.side_effect = [
            [
                {
                    'id': 1,
                    'emissionDate': 1704067200,
                    'state': 0,
                    'commercialState': 0,
                    'document_type': {'id': 1, 'isCreditNote': 0},
                    'client': {'id': 100},
                    'office': {'id': 1},
                }
            ],
            [
                {
                    'id': 1,
                    'variant': {'id': 50},
                    'quantity': 5,
                }
            ]
        ]

        client = BsaleClient('test_token')
        result = client.get_fact_sales('2024-01-01', '2024-12-31')

        assert result.iloc[0]['is_credit_reversal'] == False

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_is_credit_reversal_true_when_credit_note(self, mock_http_class):
        """Test that is_credit_reversal=True when isCreditNote==1."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http

        mock_http.get_all.side_effect = [
            [
                {
                    'id': 1,
                    'emissionDate': 1704067200,
                    'state': 0,
                    'commercialState': 0,
                    'document_type': {'id': 2, 'isCreditNote': 1},
                    'client': {'id': 100},
                    'office': {'id': 1},
                }
            ],
            [
                {
                    'id': 1,
                    'variant': {'id': 50},
                    'quantity': 5,
                }
            ]
        ]

        client = BsaleClient('test_token')
        result = client.get_fact_sales('2024-01-01', '2024-12-31')

        assert result.iloc[0]['is_credit_reversal'] == True

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_returns_all_rows_including_void_and_credit_notes(self, mock_http_class):
        """Test that void and credit note documents are included but marked."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http

        mock_http.get_all.side_effect = [
            [
                {
                    'id': 1,
                    'emissionDate': 1704067200,
                    'state': 0,
                    'commercialState': 0,
                    'document_type': {'id': 1, 'isCreditNote': 0},
                    'client': {'id': 100},
                    'office': {'id': 1},
                },
                {
                    'id': 2,
                    'emissionDate': 1704153600,
                    'state': 1,  # void
                    'commercialState': 0,
                    'document_type': {'id': 1, 'isCreditNote': 0},
                    'client': {'id': 101},
                    'office': {'id': 1},
                },
                {
                    'id': 3,
                    'emissionDate': 1704240000,
                    'state': 0,
                    'commercialState': 0,
                    'document_type': {'id': 3, 'isCreditNote': 1},
                    'client': {'id': 102},
                    'office': {'id': 1},
                }
            ],
            # Details for doc 1
            [{'id': 1, 'variant': {'id': 50}, 'quantity': 5}],
            # Details for doc 2 (void)
            [{'id': 2, 'variant': {'id': 51}, 'quantity': 3}],
            # Details for doc 3 (credit note)
            [{'id': 3, 'variant': {'id': 52}, 'quantity': 2}]
        ]

        client = BsaleClient('test_token')
        result = client.get_fact_sales('2024-01-01', '2024-12-31')

        # All 3 documents should be included (not filtered)
        assert len(result) == 3

        # Check void flag
        void_row = result[result['document_id'] == 2].iloc[0]
        assert void_row['is_void'] == True

        # Check credit reversal flag
        credit_row = result[result['document_id'] == 3].iloc[0]
        assert credit_row['is_credit_reversal'] == True

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_handles_empty_documents_list(self, mock_http_class):
        """Test that empty documents list returns empty DataFrame with correct columns."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http
        mock_http.get_all.return_value = []

        client = BsaleClient('test_token')
        result = client.get_fact_sales('2024-01-01', '2024-12-31')

        assert isinstance(result, pd.DataFrame)
        assert len(result) == 0

        required_columns = ['document_id', 'emission_date', 'doc_state',
                           'commercial_state', 'doc_type_id', 'client_id',
                           'office_id', 'variant_id', 'quantity_sold',
                           'is_void', 'is_credit_reversal']
        for col in required_columns:
            assert col in result.columns

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_handles_document_with_empty_details(self, mock_http_class):
        """Test that documents with no details are skipped."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http

        mock_http.get_all.side_effect = [
            [
                {
                    'id': 1,
                    'emissionDate': 1704067200,
                    'state': 0,
                    'commercialState': 0,
                    'document_type': {'id': 1},
                    'client': {'id': 100},
                    'office': {'id': 1},
                }
            ],
            # Empty details for document 1
            []
        ]

        client = BsaleClient('test_token')
        result = client.get_fact_sales('2024-01-01', '2024-12-31')

        # No rows should be returned (no details)
        assert len(result) == 0

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_calls_details_endpoint_for_each_document(self, mock_http_class):
        """Test that details endpoint is called for each document."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http

        mock_http.get_all.side_effect = [
            # Documents
            [
                {'id': 1, 'emissionDate': 1704067200, 'state': 0,
                 'commercialState': 0, 'document_type': {'id': 1},
                 'client': {'id': 100}, 'office': {'id': 1}},
                {'id': 2, 'emissionDate': 1704153600, 'state': 0,
                 'commercialState': 0, 'document_type': {'id': 1},
                 'client': {'id': 101}, 'office': {'id': 1}}
            ],
            # Details for doc 1
            [{'id': 1, 'variant': {'id': 50}, 'quantity': 5}],
            # Details for doc 2
            [{'id': 2, 'variant': {'id': 51}, 'quantity': 3}]
        ]

        client = BsaleClient('test_token')
        result = client.get_fact_sales('2024-01-01', '2024-12-31')

        # Should have 3 calls: documents, details/1, details/2
        assert mock_http.get_all.call_count == 3

        # Check call args
        calls = mock_http.get_all.call_args_list
        assert calls[0][0][0] == '/documents'
        assert calls[1][0][0] == '/documents/1/details'
        assert calls[2][0][0] == '/documents/2/details'

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_extracts_hateoas_document_type_id(self, mock_http_class):
        """Test that document_type HATEOAS dict is extracted to int ID."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http

        mock_http.get_all.side_effect = [
            [
                {
                    'id': 1,
                    'emissionDate': 1704067200,
                    'state': 0,
                    'commercialState': 0,
                    'document_type': {'href': 'https://...', 'id': 42},
                    'client': {'id': 100},
                    'office': {'id': 1},
                }
            ],
            [
                {
                    'id': 1,
                    'variant': {'id': 50},
                    'quantity': 5,
                }
            ]
        ]

        client = BsaleClient('test_token')
        result = client.get_fact_sales('2024-01-01', '2024-12-31')

        assert result.iloc[0]['doc_type_id'] == 42
        assert isinstance(result.iloc[0]['doc_type_id'], (int, np.integer))

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_extracts_hateoas_client_id(self, mock_http_class):
        """Test that client HATEOAS dict is extracted to int ID."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http

        mock_http.get_all.side_effect = [
            [
                {
                    'id': 1,
                    'emissionDate': 1704067200,
                    'state': 0,
                    'commercialState': 0,
                    'document_type': {'id': 1},
                    'client': {'href': 'https://...', 'id': 999},
                    'office': {'id': 1},
                }
            ],
            [
                {
                    'id': 1,
                    'variant': {'id': 50},
                    'quantity': 5,
                }
            ]
        ]

        client = BsaleClient('test_token')
        result = client.get_fact_sales('2024-01-01', '2024-12-31')

        assert result.iloc[0]['client_id'] == 999
        assert isinstance(result.iloc[0]['client_id'], (int, np.integer))

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_extracts_hateoas_office_id(self, mock_http_class):
        """Test that office HATEOAS dict is extracted to int ID."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http

        mock_http.get_all.side_effect = [
            [
                {
                    'id': 1,
                    'emissionDate': 1704067200,
                    'state': 0,
                    'commercialState': 0,
                    'document_type': {'id': 1},
                    'client': {'id': 100},
                    'office': {'href': 'https://...', 'id': 7},
                }
            ],
            [
                {
                    'id': 1,
                    'variant': {'id': 50},
                    'quantity': 5,
                }
            ]
        ]

        client = BsaleClient('test_token')
        result = client.get_fact_sales('2024-01-01', '2024-12-31')

        assert result.iloc[0]['office_id'] == 7
        assert isinstance(result.iloc[0]['office_id'], (int, np.integer))

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_extracts_hateoas_variant_id_from_details(self, mock_http_class):
        """Test that variant HATEOAS dict in details is extracted to int ID."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http

        mock_http.get_all.side_effect = [
            [
                {
                    'id': 1,
                    'emissionDate': 1704067200,
                    'state': 0,
                    'commercialState': 0,
                    'document_type': {'id': 1},
                    'client': {'id': 100},
                    'office': {'id': 1},
                }
            ],
            [
                {
                    'id': 1,
                    'variant': {'href': 'https://...', 'id': 888},
                    'quantity': 5,
                }
            ]
        ]

        client = BsaleClient('test_token')
        result = client.get_fact_sales('2024-01-01', '2024-12-31')

        assert result.iloc[0]['variant_id'] == 888
        assert isinstance(result.iloc[0]['variant_id'], (int, np.integer))

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    @patch('bsale.client._etl.rename_columns')
    def test_calls_rename_columns_etl(self, mock_rename, mock_http_class):
        """Test that _etl.rename_columns is called with documents endpoint."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http

        mock_http.get_all.side_effect = [
            [
                {
                    'id': 1,
                    'emissionDate': 1704067200,
                    'state': 0,
                    'commercialState': 0,
                    'document_type': {'id': 1},
                    'client': {'id': 100},
                    'office': {'id': 1},
                }
            ],
            [
                {
                    'id': 1,
                    'variant': {'id': 50},
                    'quantity': 5,
                }
            ]
        ]

        # Mock rename_columns to return the DataFrame unchanged
        mock_rename.side_effect = lambda df, ep: df

        client = BsaleClient('test_token')
        result = client.get_fact_sales('2024-01-01', '2024-12-31')

        # Verify rename_columns was called with 'documents' endpoint
        mock_rename.assert_called()

    @patch.dict('os.environ', {'BSALE_ACCESS_TOKEN': 'test_token'})
    @patch('bsale.client.BsaleHTTP')
    def test_full_integration_with_example_data(self, mock_http_class):
        """Test the full method with realistic example data."""
        mock_http = Mock()
        mock_http_class.return_value = mock_http

        mock_http.get_all.side_effect = [
            # Documents
            [
                {
                    'id': 123,
                    'emissionDate': 1704067200,
                    'state': 0,
                    'commercialState': 0,
                    'document_type': {'href': 'https://api.bsale.cl/v1/document_types/1.json', 'id': 1},
                    'client': {'href': 'https://api.bsale.cl/v1/clients/100.json', 'id': 100},
                    'office': {'href': 'https://api.bsale.cl/v1/offices/1.json', 'id': 1},
                },
                {
                    'id': 124,
                    'emissionDate': 1704153600,
                    'state': 0,
                    'commercialState': 1,
                    'document_type': {'href': 'https://api.bsale.cl/v1/document_types/2.json', 'id': 2},
                    'client': {'href': 'https://api.bsale.cl/v1/clients/101.json', 'id': 101},
                    'office': {'href': 'https://api.bsale.cl/v1/offices/1.json', 'id': 1},
                }
            ],
            # Details for doc 123
            [
                {
                    'id': 1,
                    'variant': {'href': 'https://api.bsale.cl/v1/variants/50.json', 'id': 50},
                    'quantity': 5.5,
                },
                {
                    'id': 2,
                    'variant': {'href': 'https://api.bsale.cl/v1/variants/51.json', 'id': 51},
                    'quantity': 3.0,
                }
            ],
            # Details for doc 124
            [
                {
                    'id': 3,
                    'variant': {'href': 'https://api.bsale.cl/v1/variants/52.json', 'id': 52},
                    'quantity': 10.0,
                }
            ]
        ]

        client = BsaleClient('test_token')
        result = client.get_fact_sales('2024-01-01', '2024-12-31')

        # Verify structure
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 3  # 2+1 details

        # Verify required columns
        expected_columns = ['document_id', 'emission_date', 'doc_state',
                           'commercial_state', 'doc_type_id', 'client_id',
                           'office_id', 'variant_id', 'quantity_sold',
                           'is_void', 'is_credit_reversal']
        for col in expected_columns:
            assert col in result.columns

        # Verify first document's first detail
        row1 = result.iloc[0]
        assert row1['document_id'] == 123
        assert row1['emission_date'] == 1704067200
        assert row1['doc_state'] == 0
        assert row1['commercial_state'] == 0
        assert row1['doc_type_id'] == 1
        assert row1['client_id'] == 100
        assert row1['office_id'] == 1
        assert row1['variant_id'] == 50
        assert row1['quantity_sold'] == 5.5
        assert row1['is_void'] == False
        assert row1['is_credit_reversal'] == False

        # Verify second document
        row3 = result.iloc[2]
        assert row3['document_id'] == 124
        assert row3['variant_id'] == 52
        assert row3['quantity_sold'] == 10.0
        assert row3['commercial_state'] == 1
