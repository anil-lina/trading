import pandas as pd
import pytest
from indicators import custom_indicators

@pytest.fixture
def sample_ohlc_data():
    """Pytest fixture to create a sample DataFrame for testing."""
    data = {
        'Open': [100, 102, 101, 103, 105],
        'High': [103, 104, 103, 106, 107],
        'Low': [99, 101, 100, 102, 104],
        'Close': [102, 103, 102, 105, 106],
        'Volume': [1000, 1200, 1100, 1500, 1600]
    }
    df = pd.DataFrame(data)
    # Ensure there's enough data for the indicator calculations
    df = pd.concat([df] * 5, ignore_index=True)
    return df

def test_add_hma(sample_ohlc_data):
    """Test the add_hma function."""
    df = custom_indicators.add_hma(sample_ohlc_data, period=10)
    assert 'HMA' in df.columns
    assert pd.api.types.is_numeric_dtype(df['HMA'])
    assert not df['HMA'].isnull().all()

def test_add_macd(sample_ohlc_data):
    """Test the add_macd function."""
    df = custom_indicators.add_macd(sample_ohlc_data, fast=12, slow=26, signal=9)
    assert 'MACD_line' in df.columns
    assert 'Signal_line' in df.columns
    assert 'MACD_histogram' in df.columns
    assert pd.api.types.is_numeric_dtype(df['MACD_line'])
    assert not df['MACD_line'].isnull().all()

def test_add_atr(sample_ohlc_data):
    """Test the add_atr function."""
    df = custom_indicators.add_atr(sample_ohlc_data, period=14)
    assert 'ATR' in df.columns
    assert pd.api.types.is_numeric_dtype(df['ATR'])
    assert not df['ATR'].isnull().all()

def test_add_all_indicators(sample_ohlc_data):
    """Test the add_all_indicators function."""
    df = custom_indicators.add_all_indicators(sample_ohlc_data)
    assert 'HMA' in df.columns
    assert 'MACD_line' in df.columns
    assert 'Signal_line' in df.columns
    assert 'MACD_histogram' in df.columns
    assert 'ATR' in df.columns
    assert not df.isnull().values.any()
