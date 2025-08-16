import pandas as pd
from indicators import custom_indicators
from utils.logger import logger

def check_crossover(series1: pd.Series, series2: pd.Series) -> bool:
    """
    Checks for a crossover in the last candle.
    Returns True if series1 crosses above series2.
    """
    return series1.iloc[-2] <= series2.iloc[-2] and series1.iloc[-1] > series2.iloc[-1]

def check_crossunder(series1: pd.Series, series2: pd.Series) -> bool:
    """
    Checks for a crossunder in the last candle.
    Returns True if series1 crosses below series2.
    """
    return series1.iloc[-2] >= series2.iloc[-2] and series1.iloc[-1] < series2.iloc[-1]

def check_call_entry(df: pd.DataFrame, macd_check_range: int = 3) -> tuple[bool, int]:
    """
    Checks for a Call option entry signal.

    Args:
        df (pd.DataFrame): DataFrame with indicator data.
        macd_check_range (int): The number of candles to look back/forward for MACD crossover.

    Returns:
        tuple[bool, int]: (True if signal is found, index of the HMA crossover candle)
    """
    # 1. Price crosses above HMA
    hma_crossover_indices = df[check_crossover(df['Close'], df['HMA'])].index
    if hma_crossover_indices.empty:
        return False, -1

    hma_crossover_idx = hma_crossover_indices[-1]
    hma_crossover_loc = df.index.get_loc(hma_crossover_idx)

    # 2. MACD crossover occurs within ±3 candles of the HMA crossover
    start_loc = max(0, hma_crossover_loc - macd_check_range)
    end_loc = min(len(df), hma_crossover_loc + macd_check_range + 1)

    relevant_period = df.iloc[start_loc:end_loc]

    macd_crossover = check_crossover(relevant_period['MACD_line'], relevant_period['Signal_line'])

    if macd_crossover:
        logger.info(f"CALL signal detected at index {hma_crossover_idx}")
        return True, hma_crossover_loc

    return False, -1

def check_put_entry(df: pd.DataFrame, macd_check_range: int = 3) -> tuple[bool, int]:
    """
    Checks for a Put option entry signal.

    Args:
        df (pd.DataFrame): DataFrame with indicator data.
        macd_check_range (int): The number of candles to look back/forward for MACD crossover.

    Returns:
        tuple[bool, int]: (True if signal is found, index of the HMA crossunder candle)
    """
    # 1. Price crosses below HMA
    hma_crossunder_indices = df[check_crossunder(df['Close'], df['HMA'])].index
    if hma_crossunder_indices.empty:
        return False, -1

    hma_crossunder_idx = hma_crossunder_indices[-1]
    hma_crossunder_loc = df.index.get_loc(hma_crossunder_idx)

    # 2. MACD crossunder occurs within ±3 candles of the HMA crossunder
    start_loc = max(0, hma_crossunder_loc - macd_check_range)
    end_loc = min(len(df), hma_crossunder_loc + macd_check_range + 1)

    relevant_period = df.iloc[start_loc:end_loc]

    macd_crossunder = check_crossunder(relevant_period['MACD_line'], relevant_period['Signal_line'])

    if macd_crossunder:
        logger.info(f"PUT signal detected at index {hma_crossunder_idx}")
        return True, hma_crossunder_loc

    return False, -1

def analyze_data(df: pd.DataFrame, config: dict) -> list[dict]:
    """
    Analyzes the data for trading signals.

    Args:
        df (pd.DataFrame): The OHLCV data.
        config (dict): A dictionary with strategy parameters.

    Returns:
        list[dict]: A list of dictionaries, each representing a triggered signal.
    """
    if df.empty:
        return []

    # Add indicators
    df_with_indicators = custom_indicators.add_all_indicators(
        df,
        hma_period=config['indicators']['HMA_PERIOD'],
        macd_fast=config['indicators']['MACD_FAST'],
        macd_slow=config['indicators']['MACD_SLOW'],
        macd_signal=config['indicators']['MACD_SIGNAL'],
        atr_period=config['indicators']['ATR_PERIOD']
    )

    df_with_indicators.dropna(inplace=True)
    if df_with_indicators.empty:
        logger.warning("DataFrame is empty after adding indicators and dropping NaNs.")
        return []

    signals = []

    # Check for Call signal
    is_call, call_idx_loc = check_call_entry(df_with_indicators)
    if is_call:
        signal_candle = df_with_indicators.iloc[call_idx_loc]
        signals.append({
            "type": "CALL",
            "ticker": config['trading']['TICKER_NAME'],
            "timestamp": signal_candle.name,
            "entry_price": signal_candle['Close'],
            "atr_at_entry": signal_candle['ATR']
        })

    # Check for Put signal
    is_put, put_idx_loc = check_put_entry(df_with_indicators)
    if is_put:
        signal_candle = df_with_indicators.iloc[put_idx_loc]
        signals.append({
            "type": "PUT",
            "ticker": config['trading']['TICKER_NAME'],
            "timestamp": signal_candle.name,
            "entry_price": signal_candle['Close'],
            "atr_at_entry": signal_candle['ATR']
        })

    return signals
