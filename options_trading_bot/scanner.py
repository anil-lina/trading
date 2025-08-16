import argparse
import tomllib # Use tomllib for Python 3.11+
import pandas as pd

from options_trading_bot.utils.logger import log
from options_trading_bot.utils.fetch_data import fetch_data_from_csv
from options_trading_bot.indicators.custom_indicators import add_indicators
from options_trading_bot.strategy.logic import find_trade_signal

def load_config(config_path='options_trading_bot/config/settings.toml') -> dict:
    """Loads the configuration from a TOML file."""
    log.info(f"Loading configuration from {config_path}")
    try:
        with open(config_path, 'rb') as f:
            config = tomllib.load(f)
        return config
    except FileNotFoundError:
        log.error(f"Configuration file not found at {config_path}")
        return {}
    except tomllib.TOMLDecodeError as e:
        log.error(f"Error decoding TOML file: {e}")
        return {}

def run_scanner(args):
    """
    Runs the stock scanner based on provided arguments and configuration.
    """
    config = load_config()
    if not config:
        log.error("Scanner cannot run without a valid configuration.")
        return

    # Override config with CLI args if provided
    tickers = [args.ticker] if args.ticker else config.get('tickers', {}).get('names', [])
    timeframe = args.timeframe if args.timeframe else config.get('trading_parameters', {}).get('timeframe')
    lookback_period = args.lookback if args.lookback else config.get('trading_parameters', {}).get('lookback_period')
    csv_path = config.get('data_settings', {}).get('csv_file_path')
    macd_window = config.get('trading_parameters', {}).get('macd_confirmation_window', 3)

    if not tickers:
        log.warning("No tickers specified in config or via CLI. Nothing to scan.")
        return

    log.info(f"Starting scanner for tickers: {tickers} with timeframe: {timeframe}")

    all_signals = []
    for ticker in tickers:
        log.info(f"--- Scanning {ticker} ---")

        # 1. Fetch data
        # For now, we use the same CSV for all tickers. This can be improved later.
        df = fetch_data_from_csv(csv_path)
        if df.empty:
            log.warning(f"No data found for {ticker}. Skipping.")
            continue

        # We can slice the dataframe to a lookback period if needed,
        # but for CSV, we usually process the whole file.
        if lookback_period:
            df = df.tail(lookback_period)

        # 2. Add indicators
        df_with_indicators = add_indicators(df)

        # 3. Find signals
        signal = find_trade_signal(df_with_indicators, macd_window)

        if signal:
            signal['ticker'] = ticker
            log.info(f"Signal found for {ticker}: {signal}")
            all_signals.append(signal)
        else:
            log.info(f"No signal found for {ticker}.")

    log.info("--- Scanner Finished ---")
    if all_signals:
        log.info(f"Total signals found: {len(all_signals)}")
        print("\n=== Trade Signals Found ===")
        for sig in all_signals:
            print(f"Ticker: {sig['ticker']}, Type: {sig['signal_type']}, Entry: {sig['entry_price']:.2f}, SL: {sig['stop_loss']:.2f}, Time: {sig['signal_candle_time']}")
        print("=========================")
    else:
        log.info("No trade signals found across all tickers.")
        print("\nNo trade signals found.")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Options Trading Bot Scanner")
    parser.add_argument('--ticker', type=str, help="Specific ticker to scan (e.g., RELIANCE)")
    parser.add_argument('--timeframe', type=str, help="Timeframe to use (e.g., 5m)")
    parser.add_argument('--lookback', type=int, help="Lookback period in number of candles")

    args = parser.parse_args()
    run_scanner(args)
