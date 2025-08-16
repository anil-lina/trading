import pandas as pd
from ..utils.logger import log
from .risk_management import calculate_stop_loss

def check_signal_at_candle(df: pd.DataFrame, i: int, macd_window: int = 3) -> dict | None:
    """
    Checks for a trading signal at a specific candle index 'i'.

    Args:
        df (pd.DataFrame): DataFrame with indicators.
        i (int): The index of the current candle to check.
        macd_window (int): The look-around window for MACD confirmation.

    Returns:
        dict or None: A signal dictionary if a trade is found, otherwise None.
    """
    if i == 0:
        return None # Cannot check the first candle

    prev_row = df.iloc[i - 1]
    curr_row = df.iloc[i]

    # --- Check for CALL signal ---
    # 1. Price crosses above HMA
    if prev_row['close'] < prev_row['HMA_14'] and curr_row['close'] > curr_row['HMA_14']:
        log.debug(f"Potential CALL signal: Price crossed above HMA at index {i}")
        # 2. Check for MACD confirmation within the window
        start_index = max(0, i - macd_window)
        end_index = min(len(df), i + macd_window + 1)

        for j in range(start_index, end_index):
            macd_row = df.iloc[j]
            if macd_row['MACD_12_26_9'] > macd_row['MACDs_12_26_9']:
                log.debug(f"MACD confirmation found for CALL at index {j}")
                stop_loss = calculate_stop_loss('CALL', curr_row)
                return {
                    'signal_type': 'CALL',
                    'entry_price': curr_row['close'],
                    'stop_loss': stop_loss,
                    'signal_candle_time': df.index[i]
                }

    # --- Check for PUT signal ---
    # 1. Price crosses below HMA
    if prev_row['close'] > prev_row['HMA_14'] and curr_row['close'] < curr_row['HMA_14']:
        log.debug(f"Potential PUT signal: Price crossed below HMA at index {i}")
        # 2. Check for MACD confirmation within the window
        start_index = max(0, i - macd_window)
        end_index = min(len(df), i + macd_window + 1)

        for j in range(start_index, end_index):
            macd_row = df.iloc[j]
            if macd_row['MACD_12_26_9'] < macd_row['MACDs_12_26_9']:
                log.debug(f"MACD confirmation found for PUT at index {j}")
                stop_loss = calculate_stop_loss('PUT', curr_row)
                return {
                    'signal_type': 'PUT',
                    'entry_price': curr_row['close'],
                    'stop_loss': stop_loss,
                    'signal_candle_time': df.index[i]
                }

    return None


def find_trade_signal(df: pd.DataFrame, macd_window: int = 3) -> dict | None:
    """
    Finds the latest trading signal by scanning backwards from the latest candle.

    Args:
        df (pd.DataFrame): DataFrame with OHLCV data and indicators.
        macd_window (int): The look-around window for MACD confirmation.

    Returns:
        dict or None: A dictionary with trade details if a signal is found, otherwise None.
    """
    log.info("Scanning for latest trade signal...")

    required_cols = ['close', 'HMA_14', 'MACD_12_26_9', 'MACDs_12_26_9']
    if not all(col in df.columns for col in required_cols):
        log.error(f"DataFrame is missing required indicator columns: {required_cols}")
        return None

    # Iterate from the last candle backwards to find the most recent signal
    for i in range(len(df) - 1, 0, -1):
        signal = check_signal_at_candle(df, i, macd_window)
        if signal:
            log.info(f"Found trade signal via scanner: {signal}")
            return signal

    log.info("No new trade signals found by scanner.")
    return None
