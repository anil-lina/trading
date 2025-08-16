import pandas as pd
import pandas_ta as ta

def add_hma(df: pd.DataFrame, period: int) -> pd.DataFrame:
    """
    Calculates and adds the Hull Moving Average (HMA) to the DataFrame.

    Args:
        df (pd.DataFrame): DataFrame with at least a 'Close' column.
        period (int): The period for the HMA calculation.

    Returns:
        pd.DataFrame: DataFrame with the 'HMA' column added.
    """
    df['HMA'] = ta.hma(df['Close'], length=period)
    return df

def add_macd(df: pd.DataFrame, fast: int, slow: int, signal: int) -> pd.DataFrame:
    """
    Calculates and adds the Moving Average Convergence Divergence (MACD) to the DataFrame.

    Args:
        df (pd.DataFrame): DataFrame with at least a 'Close' column.
        fast (int): The period for the fast-moving average.
        slow (int): The period for the slow-moving average.
        signal (int): The period for the signal line.

    Returns:
        pd.DataFrame: DataFrame with 'MACD_line', 'Signal_line', and 'MACD_histogram' columns added.
    """
    macd = ta.macd(df['Close'], fast=fast, slow=slow, signal=signal)
    df['MACD_line'] = macd[f'MACD_{fast}_{slow}_{signal}']
    df['Signal_line'] = macd[f'MACDs_{fast}_{slow}_{signal}']
    df['MACD_histogram'] = macd[f'MACDh_{fast}_{slow}_{signal}']
    return df

def add_atr(df: pd.DataFrame, period: int) -> pd.DataFrame:
    """
    Calculates and adds the Average True Range (ATR) to the DataFrame.

    Args:
        df (pd.DataFrame): DataFrame with 'High', 'Low', and 'Close' columns.
        period (int): The period for the ATR calculation.

    Returns:
        pd.DataFrame: DataFrame with the 'ATR' column added.
    """
    df['ATR'] = ta.atr(df['High'], df['Low'], df['Close'], length=period)
    return df

def add_all_indicators(df: pd.DataFrame, hma_period: int = 20, macd_fast: int = 12, macd_slow: int = 26, macd_signal: int = 9, atr_period: int = 14) -> pd.DataFrame:
    """
    Adds all required indicators (HMA, MACD, ATR) to the DataFrame.

    Args:
        df (pd.DataFrame): The input DataFrame with OHLC data.
        hma_period (int): The period for HMA.
        macd_fast (int): The fast period for MACD.
        macd_slow (int): The slow period for MACD.
        macd_signal (int): The signal period for MACD.
        atr_period (int): The period for ATR.

    Returns:
        pd.DataFrame: DataFrame with all indicator columns added.
    """
    df = add_hma(df, hma_period)
    df = add_macd(df, macd_fast, macd_slow, macd_signal)
    df = add_atr(df, atr_period)
    return df
