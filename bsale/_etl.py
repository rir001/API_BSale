"""
ETL utilities for Bsale data extraction and transformation.

This module provides pure transformation functions (no I/O) for extracting,
transforming, and loading data from the Bsale API.
"""
import pandas as pd
import numpy as np


def parse_timestamp(col):
    """
    Convert Unix integer timestamps to datetime.date objects.

    Args:
        col (pd.Series): Series with Unix integer timestamps (seconds since epoch)

    Returns:
        pd.Series: Series with datetime.date objects

    Example:
        >>> import pandas as pd
        >>> col = pd.Series([1704067200])  # 2024-01-01
        >>> parse_timestamp(col)[0]
        datetime.date(2024, 1, 1)
    """
    return pd.to_datetime(col, unit='s').dt.date


def extract_hateoas(col):
    """
    Extract integer ID from HATEOAS dict structures.

    HATEOAS dicts have structure: {'href': '...', 'id': 123}
    Returns the 'id' field as an integer.

    Args:
        col (pd.Series): Series with dicts containing 'id' key

    Returns:
        pd.Series: Series with extracted integer IDs (NaN for None/non-dict values)

    Example:
        >>> import pandas as pd
        >>> col = pd.Series([{'href': 'https://...', 'id': 456}])
        >>> extract_hateoas(col)[0]
        456
    """
    def extract_id(val):
        if val is None or (isinstance(val, float) and np.isnan(val)):
            return np.nan
        if not isinstance(val, dict):
            return np.nan
        return val.get('id', np.nan)

    return col.apply(extract_id)


def rename_columns(df, endpoint):
    """
    Rename DataFrame columns according to endpoint-specific mapping.

    Args:
        df (pd.DataFrame): Input DataFrame
        endpoint (str): Endpoint name (products, variants, stocks, documents,
                       document_types, offices)

    Returns:
        pd.DataFrame: DataFrame with renamed columns

    Mappings:
        products: id→product_id, name→product_name, state→product_state,
                 stockControl→stock_control
        variants: id→variant_id, code→sku_code, barCode→bar_code,
                 description→variant_desc, state→variant_state, product→product_id
        stocks: id→stock_id, quantity→qty_total, quantityReserved→qty_reserved,
               quantityAvailable→qty_available, variant→variant_id, office→office_id
        documents: id→document_id, emissionDate→emission_date, state→doc_state,
                  commercialState→commercial_state, document_type→doc_type_id,
                  client→client_id, office→office_id
        document_types: id→doc_type_id, name→doc_type_name, isCreditNote→is_credit_note,
                       isSalesNote→is_sales_note, isExempt→is_exempt
        offices: id→office_id, name→office_name, isVirtual→is_virtual, city→city
    """
    mappings = {
        'products': {
            'id': 'product_id',
            'name': 'product_name',
            'state': 'product_state',
            'stockControl': 'stock_control',
        },
        'variants': {
            'id': 'variant_id',
            'code': 'sku_code',
            'barCode': 'bar_code',
            'description': 'variant_desc',
            'state': 'variant_state',
            'product': 'product_id',
        },
        'stocks': {
            'id': 'stock_id',
            'quantity': 'qty_total',
            'quantityReserved': 'qty_reserved',
            'quantityAvailable': 'qty_available',
            'variant': 'variant_id',
            'office': 'office_id',
        },
        'documents': {
            'id': 'document_id',
            'emissionDate': 'emission_date',
            'state': 'doc_state',
            'commercialState': 'commercial_state',
            'document_type': 'doc_type_id',
            'client': 'client_id',
            'office': 'office_id',
        },
        'document_types': {
            'id': 'doc_type_id',
            'name': 'doc_type_name',
            'isCreditNote': 'is_credit_note',
            'isSalesNote': 'is_sales_note',
            'isExempt': 'is_exempt',
        },
        'offices': {
            'id': 'office_id',
            'name': 'office_name',
            'isVirtual': 'is_virtual',
        },
    }

    mapping = mappings.get(endpoint, {})
    # Only rename columns that exist in the DataFrame
    rename_dict = {old: new for old, new in mapping.items() if old in df.columns}
    return df.rename(columns=rename_dict)


def apply_eligibility_filters(df, endpoint):
    """
    Filter DataFrame rows based on endpoint-specific eligibility rules.

    Args:
        df (pd.DataFrame): Input DataFrame (must have renamed columns)
        endpoint (str): Endpoint name

    Returns:
        pd.DataFrame: Filtered DataFrame

    Filters:
        products: state==0 AND stockControl==1
        variants: state==0
        offices: state==0
        document_types: state==0
        documents: state==0 AND is_credit_note==0
        stocks: no filter (all eligible)
    """
    if len(df) == 0:
        return df

    if endpoint == 'products':
        return df[(df['product_state'] == 0) & (df['stock_control'] == 1)]

    elif endpoint == 'variants':
        return df[df['variant_state'] == 0]

    elif endpoint == 'offices':
        return df[df['state'] == 0]

    elif endpoint == 'document_types':
        return df[df['state'] == 0]

    elif endpoint == 'documents':
        return df[(df['doc_state'] == 0) & (df['is_credit_note'] == 0)]

    elif endpoint == 'stocks':
        # No filter for stocks
        return df

    else:
        return df


def add_derived_fields(df, endpoint):
    """
    Add derived columns based on endpoint-specific calculations.

    Args:
        df (pd.DataFrame): Input DataFrame (must have renamed columns)
        endpoint (str): Endpoint name

    Returns:
        pd.DataFrame: DataFrame with new derived columns

    Derived fields for documents:
        is_void: doc_state != 0
        is_credit_reversal: is_credit_note == 1
    """
    df = df.copy()

    if endpoint == 'documents':
        df['is_void'] = df['doc_state'] != 0
        df['is_credit_reversal'] = df['is_credit_note'] == 1

    return df
