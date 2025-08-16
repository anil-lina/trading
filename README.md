# Options Trading Bot

This project is a Python-based options trading bot that uses a rule-based strategy involving the Hull Moving Average (HMA) and MACD crossover. The system is designed to be modular, testable, and ready for future integration with a live trading broker.

## Strategy

The core strategy is as follows:

-   **Buy Call Option (ATM-1):**
    1.  The price on the option chart crosses *above* the HMA line.
    2.  A MACD crossover (MACD line > Signal line) occurs within ±3 candles of the HMA crossover.

-   **Buy Put Option (ATM+1):**
    1.  The price on the option chart crosses *below* the HMA line.
    2.  A MACD crossunder (MACD line < Signal line) occurs within ±3 candles of the HMA crossover.

-   **Risk Management:**
    -   Entry and Stop Loss are defined using the Average True Range (ATR).
    -   Only one position is held at a time.
    -   If two stop-losses are hit in a single day, trading is halted for the rest of the day.

## Project Structure

The project is organized into the following modules:

```
options_trading_bot/
├── main.py                     # Entry point to run the strategy live
├── scanner.py                  # For scanning stocks for setups
├── strategy/
│   ├── logic.py                # Implements the buy/sell logic
│   └── risk_management.py      # Contains SL and position sizing logic
├── indicators/
│   └── custom_indicators.py    # HMA, MACD, ATR functions
├── utils/
│   ├── fetch_data.py           # Fetches historical data (from CSV or broker)
│   └── logger.py               # Logging utility
├── config/
│   └── settings.toml           # Configurable parameters
├── tests/
│   ├── test_strategy.py
│   └── test_indicators.py
└── README.md
```

## How to Use

### 1. Installation

First, install the required Python packages:

```bash
pip install pandas pandas-ta toml pytest
```

### 2. Configuration

Edit the `config/settings.toml` file to set your desired trading parameters, such as the ticker, timeframe, and indicator settings.

### 3. Scanning for Signals

You can use the `scanner.py` script to scan for trading signals using historical data from a CSV file.

```bash
python -m options_trading_bot.scanner --csv path/to/your/data.csv
```

You can also override the configuration settings via command-line arguments:

```bash
python -m options_trading_bot.scanner --csv dummy_data.csv --ticker "RELIANCE" --timeframe "15m"
```

### 4. Running the Bot (Simulation)

The `main.py` script runs a simulation of the trading bot using the provided `dummy_data.csv`. It demonstrates how the bot would handle signals and risk management over time.

```bash
python -m options_trading_bot.main
```

### 5. Running Tests

To ensure everything is working correctly, you can run the unit tests using `pytest`:

```bash
python -m pytest options_trading_bot/tests/
```

## Future Development

-   Integrate a live broker API (e.g., ShoonyaApi-py) in `utils/fetch_data.py` and `main.py` for live trading.
-   Build a backtesting module to evaluate the strategy's performance on historical data.
-   Implement plotting to visualize entry/exit points and indicators on a chart.
