import pandas as pd
import pandas_ta as ta
from ..utils.logger import log

def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """
    Adds a set of technical indicators to the DataFrame.
    This function uses the pandas_ta library to calculate indicators.

    The following indicators are added:
    - HMA (Hull Moving Average)
    - MACD (Moving Average Convergence Divergence)
    - ATR (Average True Range)

    Args:
        df (pd.DataFrame): DataFrame with OHLCV data.
                           Must include 'high', 'low', and 'close' columns.

    Returns:
        pd.DataFrame: The DataFrame with indicator columns added.
    """
    log.info("Adding technical indicators...")
    try:
        # Add HMA, MACD, and ATR using the ta extension
        df.ta.hma(length=14, append=True)
        df.ta.macd(fast=12, slow=26, signal=9, append=True)
        df.ta.atr(length=14, append=True)

        # The 'append=True' argument adds the columns directly to the DataFrame.
        # Default column names are like 'HMA_14', 'MACD_12_26_9', 'ATRr_14', etc.
        # We can rename them if needed, but for now, we'll use the defaults.

        log.info("Indicators (HMA, MACD, ATR) added successfully.")
        # Drop rows with NaN values that are created by the indicators
        df.dropna(inplace=True)
        log.info(f"DataFrame shape after dropping NaN values: {df.shape}")

    except Exception as e:
        log.error(f"Error adding indicators: {e}")
        # Return original dataframe if an error occurs
        return df

    return df
