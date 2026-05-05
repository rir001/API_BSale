"""
Bsale API client module.

This module provides the BsaleClient class for interacting with the Bsale API.
"""
import os
import logging
from datetime import datetime, timezone
from dotenv import load_dotenv
import pandas as pd

from bsale._http import BsaleHTTP
from bsale import _etl

logger = logging.getLogger(__name__)


class BsaleClient:
    """
    Client for interacting with the Bsale API.

    This client handles authentication and provides methods to retrieve
    dimensional and fact data from the Bsale e-commerce platform.

    Attributes:
        token (str): The API access token for Bsale authentication.
    """

    def __init__(self, token=None):
        """
        Initialize the BsaleClient.

        Args:
            token (str, optional): The Bsale API access token. If not provided,
                it will be loaded from the BSALE_ACCESS_TOKEN environment variable
                from the .env file.

        Raises:
            ValueError: If the token is None or empty after trying to load from env.
        """
        if token is None:
            # Only load from env, don't reload the .env file if it's already loaded
            token = os.getenv('BSALE_ACCESS_TOKEN')
            if not token:
                # Try loading from .env file if not already loaded
                load_dotenv(override=False)
                token = os.getenv('BSALE_ACCESS_TOKEN')

        if not token:
            raise ValueError(
                "Token is required. Provide it as an argument or set "
                "BSALE_ACCESS_TOKEN in the .env file."
            )

        self.token = token
        self._http = BsaleHTTP(token)

    def get_dim_products(self):
        """
        Retrieve dimensional products data from Bsale.

        Returns:
            pd.DataFrame: Product dimension data with renamed columns and filters applied.
                Columns: product_id, product_name, product_state, stock_control, etc.
                Filtered: state==0 AND stockControl==1
        """
        items = self._http.get_all('/products')
        df = pd.DataFrame(items)

        # Extract HATEOAS for product_type.id -> int
        if 'product_type' in df.columns:
            df['product_type'] = _etl.extract_hateoas(df['product_type'])

        # Rename columns according to endpoint mapping
        df = _etl.rename_columns(df, 'products')

        # Apply eligibility filters: state==0 AND stockControl==1
        df = _etl.apply_eligibility_filters(df, 'products')

        return df

    def get_dim_variants(self):
        """
        Retrieve dimensional variants data from Bsale.

        Returns:
            pd.DataFrame: Variant dimension data with renamed columns and filters applied.
                Columns: variant_id, sku_code, bar_code, variant_desc, product_id, etc.
                Filtered: state==0
        """
        items = self._http.get_all('/variants')
        df = pd.DataFrame(items)

        # Extract HATEOAS for product.id and variant.id -> int
        if 'product' in df.columns:
            df['product'] = _etl.extract_hateoas(df['product'])
        if 'variant' in df.columns:
            df['variant'] = _etl.extract_hateoas(df['variant'])

        # Rename columns according to endpoint mapping
        df = _etl.rename_columns(df, 'variants')

        # Apply eligibility filters: state==0
        df = _etl.apply_eligibility_filters(df, 'variants')

        return df

    def get_dim_offices(self):
        """
        Retrieve dimensional offices data from Bsale.

        Returns:
            pd.DataFrame: Office dimension data with renamed columns and filters applied.
                Columns: office_id, office_name, is_virtual, etc.
                Filtered: state==0
        """
        items = self._http.get_all('/offices')
        df = pd.DataFrame(items)

        # Rename columns according to endpoint mapping
        df = _etl.rename_columns(df, 'offices')

        # Apply eligibility filters: state==0
        df = _etl.apply_eligibility_filters(df, 'offices')

        return df

    def get_dim_document_types(self):
        """
        Retrieve dimensional document types data from Bsale.

        Returns:
            pd.DataFrame: Document type dimension data with renamed columns.
                Columns: doc_type_id, doc_type_name, is_credit_note, is_sales_note, etc.
                Filtered: state==0
        """
        items = self._http.get_all('/document_types')
        df = pd.DataFrame(items)

        # Rename columns according to endpoint mapping
        df = _etl.rename_columns(df, 'document_types')

        # Apply eligibility filters: state==0
        df = _etl.apply_eligibility_filters(df, 'document_types')

        return df

    def get_fact_stock(self):
        """
        Fetch current stock snapshot from /stocks.json.

        Returns:
            pd.DataFrame: Stock fact data with columns: stock_id, qty_total, qty_reserved, qty_available, variant_id, office_id
                Each row represents the current stock state for a variant at an office.
        """
        # 1. Fetch from API
        items = self._http.get_all('/stocks')

        # 2. Convert to DataFrame
        df = pd.DataFrame(items)

        # Handle empty response
        if len(df) == 0:
            return pd.DataFrame(columns=['stock_id', 'qty_total', 'qty_reserved', 'qty_available', 'variant_id', 'office_id'])

        # 3. Extract HATEOAS dicts to int IDs
        if 'variant' in df.columns:
            df['variant'] = _etl.extract_hateoas(df['variant'])
        if 'office' in df.columns:
            df['office'] = _etl.extract_hateoas(df['office'])

        # 4. Rename columns
        df = _etl.rename_columns(df, 'stocks')

        # 5. Apply eligibility filters (stocks have no filter)
        df = _etl.apply_eligibility_filters(df, 'stocks')

        # 6. Return only relevant columns
        return df[['stock_id', 'qty_total', 'qty_reserved', 'qty_available', 'variant_id', 'office_id']]

    def get_fact_sales(self, start_date: str, end_date: str) -> pd.DataFrame:
        """
        Fetch and flatten sales transactions with line items.

        Args:
            start_date (str): 'YYYY-MM-DD' format
            end_date (str): 'YYYY-MM-DD' format

        Returns:
            DataFrame with one row per (document, variant) pair.
            Columns: document_id, emission_date, doc_state, commercial_state, doc_type_id,
                     client_id, office_id, variant_id, quantity_sold, is_void, is_credit_reversal
        """
        # 1. Parse dates to Unix timestamps (UTC)
        t1 = int(datetime.strptime(start_date, '%Y-%m-%d').replace(tzinfo=timezone.utc).timestamp())
        t2 = int(datetime.strptime(end_date, '%Y-%m-%d').replace(tzinfo=timezone.utc).timestamp())

        # 2. Fetch documents within date range
        docs = self._http.get_all('/documents', {'emissiondaterange': [t1, t2]})

        # Handle empty documents
        if not docs:
            return pd.DataFrame(columns=[
                'document_id', 'emission_date', 'doc_state', 'commercial_state',
                'doc_type_id', 'client_id', 'office_id', 'variant_id',
                'quantity_sold', 'is_void', 'is_credit_reversal'
            ])

        # 3. For each document, fetch details and flatten
        rows = []
        for i, doc in enumerate(docs):
            logger.info(f"Fetching details for document {i+1}/{len(docs)}...")
            details = self._http.get_all(f"/documents/{doc['id']}/details")

            # Skip documents with no details
            if not details:
                continue

            # Extract document type info
            doc_type = doc.get('document_type', {})
            is_credit_note = doc_type.get('isCreditNote', 0) if isinstance(doc_type, dict) else 0

            for detail in details:
                variant = detail.get('variant', {})
                variant_id = variant.get('id') if isinstance(variant, dict) else variant

                row = {
                    'document_id': doc['id'],
                    'emission_date': doc['emissionDate'],
                    'doc_state': doc['state'],
                    'commercial_state': doc['commercialState'],
                    'doc_type_id': doc_type.get('id') if isinstance(doc_type, dict) else doc_type,
                    'client_id': doc['client'].get('id') if isinstance(doc['client'], dict) else doc['client'],
                    'office_id': doc['office'].get('id') if isinstance(doc['office'], dict) else doc['office'],
                    'variant_id': variant_id,
                    'quantity_sold': detail['quantity'],
                    'is_void': doc['state'] != 0,
                    'is_credit_reversal': is_credit_note == 1,
                }
                rows.append(row)

        # 4. Create DataFrame
        df = pd.DataFrame(rows)

        # Handle empty DataFrame (all documents had no details)
        if len(df) == 0:
            return pd.DataFrame(columns=[
                'document_id', 'emission_date', 'doc_state', 'commercial_state',
                'doc_type_id', 'client_id', 'office_id', 'variant_id',
                'quantity_sold', 'is_void', 'is_credit_reversal'
            ])

        # 5. Rename columns using _etl
        df = _etl.rename_columns(df, 'documents')

        # 6. Return clean DataFrame
        return df
