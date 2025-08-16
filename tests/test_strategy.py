import pandas as pd
import pytest
from strategy.risk_management import RiskManager
from strategy import logic
from indicators import custom_indicators

@pytest.fixture
def risk_manager():
    """Pytest fixture for a RiskManager instance."""
    return RiskManager(max_sl_hits_per_day=2)

def test_risk_manager_initialization(risk_manager):
    """Test that the RiskManager initializes correctly."""
    assert risk_manager.get_sl_hits_today() == 0
    assert risk_manager.is_trading_allowed() is True

def test_risk_manager_sl_limit(risk_manager):
    """Test the daily stop-loss limit functionality."""
    assert risk_manager.is_trading_allowed() is True
    risk_manager.record_sl_hit()
    assert risk_manager.get_sl_hits_today() == 1
    assert risk_manager.is_trading_allowed() is True
    risk_manager.record_sl_hit()
    assert risk_manager.get_sl_hits_today() == 2
    assert risk_manager.is_trading_allowed() is False

def test_stop_loss_calculation(risk_manager):
    """Test the stop-loss price calculation."""
    # Test for CALL option
    call_sl = risk_manager.calculate_stop_loss(entry_price=100, atr=2, sl_multiplier=1.5, is_call=True)
    assert call_sl == 97.0
    # Test for PUT option
    put_sl = risk_manager.calculate_stop_loss(entry_price=100, atr=2, sl_multiplier=1.5, is_call=False)
    assert put_sl == 103.0

@pytest.fixture
def sample_data_for_signals():
    """Create a DataFrame that can be manipulated to create signal conditions."""
    close = [100, 101, 102, 103, 108, 109, 110]
    data = {'Close': close, 'High': [c + 2 for c in close], 'Low': [c - 2 for c in close]}
    df = pd.DataFrame(data)
    df = pd.concat([df] * 5, ignore_index=True) # Make it long enough for indicators

    # Add indicators
    df = custom_indicators.add_all_indicators(df)
    return df

def test_call_signal_detection(sample_data_for_signals):
    """Test the check_call_entry function with manufactured data."""
    df = sample_data_for_signals.copy()

    # Manipulate data to create a clear signal
    # 1. HMA crossover: Make the last close price cross above the HMA
    df.loc[df.index[-1], 'HMA'] = df['Close'].iloc[-1] - 0.1
    df.loc[df.index[-2], 'HMA'] = df['Close'].iloc[-2] + 0.1

    # 2. MACD crossover: Make the MACD line cross above the signal line recently
    df.loc[df.index[-1], 'MACD_line'] = 1.1
    df.loc[df.index[-1], 'Signal_line'] = 1.0
    df.loc[df.index[-2], 'MACD_line'] = 0.9
    df.loc[df.index[-2], 'Signal_line'] = 1.0

    is_call, _ = logic.check_call_entry(df)
    assert is_call is True

def test_put_signal_detection(sample_data_for_signals):
    """Test the check_put_entry function with manufactured data."""
    df = sample_data_for_signals.copy()

    # Manipulate data to create a clear signal
    # 1. HMA crossunder
    df.loc[df.index[-1], 'HMA'] = df['Close'].iloc[-1] + 0.1
    df.loc[df.index[-2], 'HMA'] = df['Close'].iloc[-2] - 0.1

    # 2. MACD crossunder
    df.loc[df.index[-1], 'MACD_line'] = 0.9
    df.loc[df.index[-1], 'Signal_line'] = 1.0
    df.loc[df.index[-2], 'MACD_line'] = 1.1
    df.loc[df.index[-2], 'Signal_line'] = 1.0

    is_put, _ = logic.check_put_entry(df)
    assert is_put is True
