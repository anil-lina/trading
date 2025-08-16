import toml
import pandas as pd
from utils import fetch_data
from strategy import logic
from indicators import custom_indicators
from strategy.risk_management import RiskManager
from utils.logger import logger
from utils.plotting import plot_results

def run_backtest():
    """
    Runs a backtest of the trading strategy and generates a results plot.
    """
    logger.info("Starting backtest...")

    # Load configuration
    try:
        with open("config/settings.toml", "r") as f:
            config = toml.load(f)
    except FileNotFoundError:
        logger.error("Config file not found. Please ensure 'config/settings.toml' exists.")
        return

    # --- Backtest Configuration ---
    # Add a take-profit multiplier for the backtest
    tp_atr_multiplier = 3.0

    # Load data and add indicators
    data = fetch_data.fetch_csv_data("dummy_data.csv")
    if data.empty:
        logger.error("Could not load data for backtest.")
        return

    data = custom_indicators.add_all_indicators(
        data,
        hma_period=config['indicators']['HMA_PERIOD'],
        macd_fast=config['indicators']['MACD_FAST'],
        macd_slow=config['indicators']['MACD_SLOW'],
        macd_signal=config['indicators']['MACD_SIGNAL'],
        atr_period=config['indicators']['ATR_PERIOD']
    )
    data.dropna(inplace=True)

    # Initialize
    risk_manager = RiskManager(max_sl_hits_per_day=config['trading']['MAX_SL_HITS_PER_DAY'])
    completed_trades = []
    active_trade = None

    logger.info(f"Processing {len(data)} candles...")
    for i in range(1, len(data)):
        current_candle = data.iloc[i]
        historical_data_slice = data.iloc[:i+1]

        # --- Check for exit on active trade ---
        if active_trade:
            exit_reason = None
            current_price = current_candle['Close']

            if active_trade['type'] == 'CALL':
                if current_price <= active_trade['stop_loss']:
                    exit_reason = "SL"
                elif current_price >= active_trade['take_profit']:
                    exit_reason = "TP"
            elif active_trade['type'] == 'PUT':
                if current_price >= active_trade['stop_loss']:
                    exit_reason = "SL"
                elif current_price <= active_trade['take_profit']:
                    exit_reason = "TP"

            if exit_reason:
                active_trade['exit_price'] = current_price
                active_trade['exit_time'] = current_candle.name
                active_trade['exit_reason'] = exit_reason
                if exit_reason == "SL":
                    risk_manager.record_sl_hit()

                completed_trades.append(active_trade)
                active_trade = None

        # --- Check for new entry signal ---
        if not active_trade and risk_manager.is_trading_allowed():
            signals = logic.analyze_data(historical_data_slice.tail(config['trading']['LOOKBACK_PERIOD']), config)
            if signals:
                signal = signals[0] # Take the first signal

                is_call = signal['type'] == 'CALL'
                entry_price = signal['entry_price']
                atr_at_entry = signal['atr_at_entry']

                sl = risk_manager.calculate_stop_loss(entry_price, atr_at_entry, config['trading']['STOP_LOSS_ATR_MULTIPLIER'], is_call)
                tp = entry_price + (atr_at_entry * tp_atr_multiplier) if is_call else entry_price - (atr_at_entry * tp_atr_multiplier)

                active_trade = {
                    "type": signal['type'],
                    "entry_price": entry_price,
                    "entry_time": signal['timestamp'],
                    "stop_loss": sl,
                    "take_profit": tp
                }

    # --- Calculate and Print Performance Metrics ---
    if not completed_trades:
        logger.info("No trades were executed during the backtest.")
    else:
        total_trades = len(completed_trades)
        wins = [t for t in completed_trades if (t['type'] == 'CALL' and t['exit_price'] > t['entry_price']) or (t['type'] == 'PUT' and t['exit_price'] < t['entry_price'])]
        win_rate = len(wins) / total_trades if total_trades > 0 else 0

        pnl = 0
        for t in completed_trades:
            if t['type'] == 'CALL':
                pnl += t['exit_price'] - t['entry_price']
            else:
                pnl += t['entry_price'] - t['exit_price']

        logger.info("--- Backtest Results ---")
        logger.info(f"Total Trades: {total_trades}")
        logger.info(f"Win Rate: {win_rate:.2%}")
        logger.info(f"Total P/L: {pnl:.2f}")
        logger.info("------------------------")

    # --- Generate the plot ---
    plot_results(data, completed_trades, config)

    logger.info("Backtest finished.")

if __name__ == "__main__":
    run_backtest()
