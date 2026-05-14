import os
import sys
import pandas as pd
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from extract_csv import extract_and_transform

def test_csv_processing():
    # Path to test CSV (in the same unittesting folder)
    test_file = os.path.join(os.path.dirname(__file__), "test_data.csv")
    
    # 1. Test with normal data
    result = extract_and_transform(test_file)
    assert isinstance(result, pd.DataFrame)  # Check return type
    assert not result.empty  # Check not empty
    
    # 2. Test columns
    expected_columns = {'timestamp', 'branch', 'products', 'order_total', 
                       'payment_method', 'product_name', 'price', 
                       'orderGUID', 'locationID'}
    assert set(result.columns) >= expected_columns  # Check required columns exist
    
    # 3. Test PII removal
    assert 'customer_name' not in result.columns
    assert 'card_number' not in result.columns

def test_empty_file():
    # 4. Test empty CSV (create an empty.csv file first)
    empty_file = os.path.join(os.path.dirname(__file__), "empty.csv")
    assert extract_and_transform(empty_file) is None  # Should return None