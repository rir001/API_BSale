"""
Test suite for ETL transformation functions.
Following TDD: tests first, then implementation.
"""
import pytest
import pandas as pd
import numpy as np
from datetime import date
from bsale._etl import (
    parse_timestamp,
    extract_hateoas,
    rename_columns,
    apply_eligibility_filters,
    add_derived_fields,
)


class TestParseTimestamp:
    """Test parse_timestamp function."""

    def test_parse_timestamp_single_value(self):
        """Test parsing a single Unix timestamp."""
        col = pd.Series([1704067200])  # 2024-01-01
        result = parse_timestamp(col)
        assert result[0] == date(2024, 1, 1)

    def test_parse_timestamp_multiple_values(self):
        """Test parsing multiple Unix timestamps."""
        col = pd.Series([1704067200, 1709251200, 1712929600])  # Jan, Mar, Apr 2024
        result = parse_timestamp(col)
        assert result[0] == date(2024, 1, 1)
        assert result[1] == date(2024, 3, 1)
        assert result[2] == date(2024, 4, 12)

    def test_parse_timestamp_zero_value(self):
        """Test parsing zero timestamp (epoch start)."""
        col = pd.Series([0])
        result = parse_timestamp(col)
        assert result[0] == date(1970, 1, 1)

    def test_parse_timestamp_returns_date_objects(self):
        """Test that result contains date objects not datetime."""
        col = pd.Series([1704067200])
        result = parse_timestamp(col)
        assert isinstance(result[0], date)

    def test_parse_timestamp_empty_series(self):
        """Test parsing an empty series."""
        col = pd.Series([], dtype='int64')
        result = parse_timestamp(col)
        assert len(result) == 0

    def test_parse_timestamp_preserves_nan(self):
        """Test that NaN values are handled gracefully."""
        col = pd.Series([1704067200, np.nan, 1709251200])
        result = parse_timestamp(col)
        assert result[0] == date(2024, 1, 1)
        # NaT becomes NaT, which is pandas' representation of None/null
        assert pd.isna(result[1])
        assert result[2] == date(2024, 3, 1)


class TestExtractHateoas:
    """Test extract_hateoas function."""

    def test_extract_hateoas_simple(self):
        """Test extracting ID from HATEOAS dict."""
        col = pd.Series([{'href': 'https://api.bsale.cl/v1/products/456', 'id': 456}])
        result = extract_hateoas(col)
        assert result[0] == 456

    def test_extract_hateoas_multiple_values(self):
        """Test extracting IDs from multiple HATEOAS dicts."""
        col = pd.Series([
            {'href': 'https://api.bsale.cl/v1/products/1', 'id': 1},
            {'href': 'https://api.bsale.cl/v1/products/2', 'id': 2},
            {'href': 'https://api.bsale.cl/v1/products/3', 'id': 3},
        ])
        result = extract_hateoas(col)
        assert list(result) == [1, 2, 3]

    def test_extract_hateoas_with_none(self):
        """Test handling None values."""
        col = pd.Series([{'href': 'https://...', 'id': 123}, None, {'href': 'https://...', 'id': 456}])
        result = extract_hateoas(col)
        assert result[0] == 123
        assert pd.isna(result[1])
        assert result[2] == 456

    def test_extract_hateoas_with_nan(self):
        """Test handling NaN values."""
        col = pd.Series([{'href': 'https://...', 'id': 123}, np.nan, {'href': 'https://...', 'id': 456}])
        result = extract_hateoas(col)
        assert result[0] == 123
        assert pd.isna(result[1])
        assert result[2] == 456

    def test_extract_hateoas_non_dict_value(self):
        """Test handling non-dict values."""
        col = pd.Series([{'href': 'https://...', 'id': 123}, 'not_a_dict', {'href': 'https://...', 'id': 456}])
        result = extract_hateoas(col)
        assert result[0] == 123
        assert pd.isna(result[1])
        assert result[2] == 456

    def test_extract_hateoas_empty_series(self):
        """Test extracting from empty series."""
        col = pd.Series([], dtype='object')
        result = extract_hateoas(col)
        assert len(result) == 0

    def test_extract_hateoas_missing_id_key(self):
        """Test handling dict without 'id' key."""
        col = pd.Series([{'href': 'https://...'}, {'href': 'https://...', 'id': 456}])
        result = extract_hateoas(col)
        assert pd.isna(result[0])
        assert result[1] == 456


class TestRenameColumns:
    """Test rename_columns function."""

    def test_rename_columns_products(self):
        """Test renaming columns for products endpoint."""
        df = pd.DataFrame({
            'id': [1, 2],
            'name': ['Product A', 'Product B'],
            'state': [0, 1],
            'stockControl': [1, 0],
        })
        result = rename_columns(df, 'products')
        assert 'product_id' in result.columns
        assert 'product_name' in result.columns
        assert 'product_state' in result.columns
        assert 'stock_control' in result.columns
        assert 'id' not in result.columns
        assert 'name' not in result.columns

    def test_rename_columns_variants(self):
        """Test renaming columns for variants endpoint."""
        df = pd.DataFrame({
            'id': [1, 2],
            'code': ['SKU1', 'SKU2'],
            'barCode': ['123', '456'],
            'description': ['Desc1', 'Desc2'],
            'state': [0, 1],
            'product': [{'id': 10}, {'id': 11}],
        })
        result = rename_columns(df, 'variants')
        assert 'variant_id' in result.columns
        assert 'sku_code' in result.columns
        assert 'bar_code' in result.columns
        assert 'variant_desc' in result.columns
        assert 'variant_state' in result.columns
        assert 'product_id' in result.columns

    def test_rename_columns_stocks(self):
        """Test renaming columns for stocks endpoint."""
        df = pd.DataFrame({
            'id': [1, 2],
            'quantity': [100, 200],
            'quantityReserved': [10, 20],
            'quantityAvailable': [90, 180],
            'variant': [{'id': 5}, {'id': 6}],
            'office': [{'id': 3}, {'id': 4}],
        })
        result = rename_columns(df, 'stocks')
        assert 'stock_id' in result.columns
        assert 'qty_total' in result.columns
        assert 'qty_reserved' in result.columns
        assert 'qty_available' in result.columns
        assert 'variant_id' in result.columns
        assert 'office_id' in result.columns

    def test_rename_columns_documents(self):
        """Test renaming columns for documents endpoint."""
        df = pd.DataFrame({
            'id': [1, 2],
            'emissionDate': [1704067200, 1709251200],
            'state': [0, 1],
            'commercialState': ['draft', 'issued'],
            'document_type': [{'id': 3}, {'id': 4}],
            'client': [{'id': 100}, {'id': 101}],
            'office': [{'id': 2}, {'id': 3}],
        })
        result = rename_columns(df, 'documents')
        assert 'document_id' in result.columns
        assert 'emission_date' in result.columns
        assert 'doc_state' in result.columns
        assert 'commercial_state' in result.columns
        assert 'doc_type_id' in result.columns
        assert 'client_id' in result.columns
        assert 'office_id' in result.columns

    def test_rename_columns_document_types(self):
        """Test renaming columns for document_types endpoint."""
        df = pd.DataFrame({
            'id': [1, 2],
            'name': ['Invoice', 'Note'],
            'isCreditNote': [0, 1],
            'isSalesNote': [0, 1],
            'isExempt': [0, 0],
            'state': [0, 1],
        })
        result = rename_columns(df, 'document_types')
        assert 'doc_type_id' in result.columns
        assert 'doc_type_name' in result.columns
        assert 'is_credit_note' in result.columns
        assert 'is_sales_note' in result.columns
        assert 'is_exempt' in result.columns
        assert 'state' in result.columns  # state is not renamed for document_types

    def test_rename_columns_offices(self):
        """Test renaming columns for offices endpoint."""
        df = pd.DataFrame({
            'id': [1, 2],
            'name': ['Office A', 'Office B'],
            'state': [0, 1],
            'isVirtual': [0, 1],
            'city': ['Santiago', 'Valparaiso'],
        })
        result = rename_columns(df, 'offices')
        assert 'office_id' in result.columns
        assert 'office_name' in result.columns
        assert 'state' in result.columns
        assert 'is_virtual' in result.columns
        assert 'city' in result.columns

    def test_rename_columns_preserves_data(self):
        """Test that renaming preserves data integrity."""
        df = pd.DataFrame({
            'id': [1, 2, 3],
            'name': ['A', 'B', 'C'],
            'state': [0, 1, 0],
            'stockControl': [1, 0, 1],
        })
        result = rename_columns(df, 'products')
        assert list(result['product_id']) == [1, 2, 3]
        assert list(result['product_name']) == ['A', 'B', 'C']
        assert list(result['product_state']) == [0, 1, 0]
        assert list(result['stock_control']) == [1, 0, 1]

    def test_rename_columns_empty_dataframe(self):
        """Test renaming columns on empty DataFrame."""
        df = pd.DataFrame({
            'id': pd.Series([], dtype='int64'),
            'name': pd.Series([], dtype='str'),
            'state': pd.Series([], dtype='int64'),
            'stockControl': pd.Series([], dtype='int64'),
        })
        result = rename_columns(df, 'products')
        assert len(result) == 0
        assert 'product_id' in result.columns

    def test_rename_columns_partial_columns(self):
        """Test renaming when some expected columns are missing."""
        df = pd.DataFrame({
            'id': [1, 2],
            'name': ['A', 'B'],
            'state': [0, 1],
            # stockControl is missing
        })
        result = rename_columns(df, 'products')
        assert 'product_id' in result.columns
        assert 'product_name' in result.columns
        assert 'product_state' in result.columns
        assert 'stock_control' not in result.columns  # Missing column stays missing


class TestApplyEligibilityFilters:
    """Test apply_eligibility_filters function."""

    def test_filter_products_state_and_stock_control(self):
        """Test products filter: state==0 AND stockControl==1."""
        df = pd.DataFrame({
            'product_id': [1, 2, 3, 4],
            'product_state': [0, 0, 1, 1],
            'stock_control': [1, 0, 1, 0],
        })
        result = apply_eligibility_filters(df, 'products')
        assert len(result) == 1
        assert result['product_id'].iloc[0] == 1

    def test_filter_variants_state(self):
        """Test variants filter: state==0."""
        df = pd.DataFrame({
            'variant_id': [1, 2, 3],
            'variant_state': [0, 0, 1],
        })
        result = apply_eligibility_filters(df, 'variants')
        assert len(result) == 2
        assert list(result['variant_id']) == [1, 2]

    def test_filter_offices_state(self):
        """Test offices filter: state==0."""
        df = pd.DataFrame({
            'office_id': [1, 2, 3],
            'state': [0, 1, 0],
        })
        result = apply_eligibility_filters(df, 'offices')
        assert len(result) == 2
        assert list(result['office_id']) == [1, 3]

    def test_filter_document_types_state(self):
        """Test document_types filter: state==0."""
        df = pd.DataFrame({
            'doc_type_id': [1, 2, 3],
            'state': [0, 0, 1],
        })
        result = apply_eligibility_filters(df, 'document_types')
        assert len(result) == 2
        assert list(result['doc_type_id']) == [1, 2]

    def test_filter_stocks_no_filter(self):
        """Test stocks have no eligibility filter."""
        df = pd.DataFrame({
            'stock_id': [1, 2, 3],
            'qty_total': [10, 20, 30],
        })
        result = apply_eligibility_filters(df, 'stocks')
        assert len(result) == 3
        assert list(result['stock_id']) == [1, 2, 3]

    def test_filter_documents_state_and_credit_note(self):
        """Test documents filter: state==0 AND is_credit_note==0."""
        df = pd.DataFrame({
            'document_id': [1, 2, 3, 4, 5],
            'doc_state': [0, 0, 1, 0, 0],
            'is_credit_note': [0, 1, 0, 0, 1],
        })
        result = apply_eligibility_filters(df, 'documents')
        # Only doc_id 1 and 4: state==0 AND is_credit_note==0
        assert len(result) == 2
        assert list(result['document_id']) == [1, 4]

    def test_filter_empty_dataframe(self):
        """Test filtering empty DataFrame returns empty."""
        df = pd.DataFrame({
            'product_id': pd.Series([], dtype='int64'),
            'product_state': pd.Series([], dtype='int64'),
            'stock_control': pd.Series([], dtype='int64'),
        })
        result = apply_eligibility_filters(df, 'products')
        assert len(result) == 0

    def test_filter_all_excluded(self):
        """Test filtering that excludes all rows."""
        df = pd.DataFrame({
            'product_id': [1, 2, 3],
            'product_state': [1, 1, 1],
            'stock_control': [0, 0, 1],
        })
        result = apply_eligibility_filters(df, 'products')
        assert len(result) == 0

    def test_filter_preserves_all_columns(self):
        """Test that filtering preserves all columns."""
        df = pd.DataFrame({
            'product_id': [1, 2, 3],
            'product_state': [0, 0, 1],
            'stock_control': [1, 1, 1],
            'product_name': ['A', 'B', 'C'],
            'extra_col': [100, 200, 300],
        })
        result = apply_eligibility_filters(df, 'products')
        assert 'product_name' in result.columns
        assert 'extra_col' in result.columns
        assert len(result) == 2


class TestAddDerivedFields:
    """Test add_derived_fields function."""

    def test_add_derived_fields_documents_is_void(self):
        """Test documents: is_void = (doc_state != 0)."""
        df = pd.DataFrame({
            'document_id': [1, 2, 3],
            'doc_state': [0, 1, 2],
            'is_credit_note': [0, 0, 0],
        })
        result = add_derived_fields(df, 'documents')
        assert 'is_void' in result.columns
        assert list(result['is_void']) == [False, True, True]

    def test_add_derived_fields_documents_is_credit_reversal(self):
        """Test documents: is_credit_reversal = (is_credit_note == 1)."""
        df = pd.DataFrame({
            'document_id': [1, 2, 3],
            'doc_state': [0, 0, 0],
            'is_credit_note': [0, 1, 0],
        })
        result = add_derived_fields(df, 'documents')
        assert 'is_credit_reversal' in result.columns
        assert list(result['is_credit_reversal']) == [False, True, False]

    def test_add_derived_fields_documents_both_fields(self):
        """Test documents with both derived fields."""
        df = pd.DataFrame({
            'document_id': [1, 2, 3, 4],
            'doc_state': [0, 1, 0, 1],
            'is_credit_note': [0, 0, 1, 1],
        })
        result = add_derived_fields(df, 'documents')
        assert 'is_void' in result.columns
        assert 'is_credit_reversal' in result.columns
        assert list(result['is_void']) == [False, True, False, True]
        assert list(result['is_credit_reversal']) == [False, False, True, True]

    def test_add_derived_fields_products_no_fields(self):
        """Test products endpoint has no derived fields."""
        df = pd.DataFrame({
            'product_id': [1, 2],
            'product_name': ['A', 'B'],
        })
        result = add_derived_fields(df, 'products')
        assert 'is_void' not in result.columns
        assert 'is_credit_reversal' not in result.columns
        assert len(result.columns) == 2

    def test_add_derived_fields_variants_no_fields(self):
        """Test variants endpoint has no derived fields."""
        df = pd.DataFrame({
            'variant_id': [1, 2],
            'sku_code': ['A', 'B'],
        })
        result = add_derived_fields(df, 'variants')
        assert 'is_void' not in result.columns
        assert len(result.columns) == 2

    def test_add_derived_fields_stocks_no_fields(self):
        """Test stocks endpoint has no derived fields."""
        df = pd.DataFrame({
            'stock_id': [1, 2],
            'qty_total': [100, 200],
        })
        result = add_derived_fields(df, 'stocks')
        assert len(result.columns) == 2

    def test_add_derived_fields_preserves_existing_data(self):
        """Test that derived fields don't modify existing columns."""
        df = pd.DataFrame({
            'document_id': [1, 2],
            'doc_state': [0, 1],
            'is_credit_note': [0, 1],
            'client_id': [10, 20],
        })
        result = add_derived_fields(df, 'documents')
        assert list(result['document_id']) == [1, 2]
        assert list(result['doc_state']) == [0, 1]
        assert list(result['is_credit_note']) == [0, 1]
        assert list(result['client_id']) == [10, 20]

    def test_add_derived_fields_empty_dataframe(self):
        """Test adding derived fields to empty DataFrame."""
        df = pd.DataFrame({
            'document_id': pd.Series([], dtype='int64'),
            'doc_state': pd.Series([], dtype='int64'),
            'is_credit_note': pd.Series([], dtype='int64'),
        })
        result = add_derived_fields(df, 'documents')
        assert 'is_void' in result.columns
        assert 'is_credit_reversal' in result.columns
        assert len(result) == 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
