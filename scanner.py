import argparse
import toml
import pandas as pd

from utils import fetch_data
from strategy import logic
from utils.logger import logger

def main():
    """
    Main function to run the scanner.
    """
    parser = argparse.ArgumentParser(description="Scan stocks for trading signals.")
    parser.add_argument("--ticker", type=str, help="Ticker symbol to scan.")
    parser.add_argument("--timeframe", type=str, help="Timeframe for the data (e.g., '1m', '5m').")
    parser.add_argument("--lookback", type=int, help="Number of candles to look back.")
    parser.add_argument("--csv", type=str, help="Path to CSV file for historical data.")

    args = parser.parse_args()

    # Load configuration
    try:
        with open("config/settings.toml", "r") as f:
            config = toml.load(f)
    except FileNotFoundError:
        logger.error("Config file not found. Please ensure 'config/settings.toml' exists.")
        return

    # Override config with CLI arguments if provided
    if args.ticker:
        config['trading']['TICKER_NAME'] = args.ticker
    if args.timeframe:
        config['trading']['TIMEFRAME'] = args.timeframe
    if args.lookback:
        config['trading']['LOOKBACK_PERIOD'] = args.lookback

    # Fetch data
    if args.csv:
        data = fetch_data.fetch_csv_data(args.csv)
    else:
        # Placeholder for fetching from broker
        logger.info("No CSV provided, attempting to fetch from broker (not implemented).")
        data = fetch_data.fetch_broker_data(
            config['trading']['TICKER_NAME'],
            config['trading']['TIMEFRAME'],
            config['trading']['LOOKBACK_PERIOD']
        )

    if data.empty:
        logger.warning("No data to analyze.")
        return

    # Apply lookback period
    data = data.tail(config['trading']['LOOKBACK_PERIOD'])

    # Analyze data for signals
    signals = logic.analyze_data(data, config)

    # Print signals
    if signals:
        logger.info(f"Found {len(signals)} signal(s) for {config['trading']['TICKER_NAME']}:")
        for signal in signals:
            print(signal)
    else:
        logger.info(f"No signals found for {config['trading']['TICKER_NAME']}.")

if __name__ == "__main__":
    main()
