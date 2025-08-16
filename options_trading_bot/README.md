# Options Trading Bot

This project is a Python-based options trading bot that uses a rule-based strategy involving the Hull Moving Average (HMA) and MACD crossover. The system is designed to be modular, testable, and extensible for live trading.

## Strategy Logic

The core strategy is as follows:

-   **Buy Call Option (ATM-1):**
    1.  The price on the option chart crosses *above* the HMA line.
    2.  A MACD crossover (MACD line > Signal line) occurs within ±3 candles of the HMA crossover.

-   **Buy Put Option (ATM+1):**
    1.  The price on the option chart crosses *below* the HMA line.
    2.  A MACD crossover (MACD line < Signal line) occurs within ±3 candles of the HMA crossover.

-   **Risk Management:**
    -   Only one position is held at a time.
    -   If two stop-losses are hit in a single day, trading stops for that day.
    -   Stop-loss is defined by the low (for calls) or high (for puts) of the entry candle.

## Project Structure

```
options_trading_bot/
├── main.py                     # Entry point for live trading (simulated)
├── scanner.py                  # Scans for signals using historical/CSV data
├── strategy/
│   ├── __init__.py
│   ├── logic.py                # Implements the core HMA + MACD strategy
│   └── risk_management.py      # Handles SL, position sizing, and daily limits
├── indicators/
│   ├── __init__.py
│   └── custom_indicators.py    # Functions for HMA, MACD, ATR
├── utils/
│   ├── __init__.py
│   ├── fetch_data.py           # Fetches data from CSV (placeholder for API)
│   └── logger.py               # Configures logging
├── config/
│   └── settings.toml           # All configurable parameters
├── tests/
│   ├── test_strategy.py
│   └── test_indicators.py
├── data/
│   └── sample_data.csv         # Sample data for testing
└── README.md
```

## Setup

1.  **Install Dependencies:**
    This project requires Python 3.11+. You can install the necessary packages using pip:
    ```bash
    pip install pandas pandas-ta
    ```

## How to Run

### 1. Run the Scanner

The scanner can be used to find trading signals in historical data (from a CSV file).

-   **Configure the scanner:**
    Edit `config/settings.toml` to set the tickers you want to scan and the path to your data file.

-   **Run from the command line:**
    Navigate to the root of the project (outside the `options_trading_bot` directory) and run:
    ```bash
    python -m options_trading_bot.scanner
    ```

-   **Override settings with CLI arguments:**
    You can also specify a ticker, timeframe, or lookback period directly.
    ```bash
    python -m options_trading_bot.scanner --ticker RELIANCE --timeframe 15m
    ```

### 2. Run the Unit Tests

To ensure all components are working correctly, run the test suite:
```bash
python -m unittest discover options_trading_bot/tests
```

### 3. Run the Backtester

The backtester simulates the strategy over the entire history of a dataset. It will output a performance report to the console and generate a chart (`backtest_chart.png` by default) showing all the trades.

```bash
python -m options_trading_bot.backtester
```

You can specify a different output file for the chart:
```bash
python -m options_trading_bot.backtester --output my_trades.png
```

### 4. Run the Live Bot (Simulation)

The `main.py` file is set up to simulate a live trading environment. It currently does not connect to a broker.
```bash
python -m options_trading_bot.main
```
This will log a warning that live data fetching is not implemented and then exit.
