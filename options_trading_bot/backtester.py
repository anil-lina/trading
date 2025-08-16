import argparse
import tomllib
import pandas as pd

from options_trading_bot.utils.logger import log
from options_trading_bot.scanner import load_config
from options_trading_bot.utils.fetch_data import fetch_data_from_csv
from options_trading_bot.indicators.custom_indicators import add_indicators
from options_trading_bot.strategy.logic import check_signal_at_candle
from options_trading_bot.strategy.risk_management import RiskManager, calculate_stop_loss
from options_trading_bot.utils.visualization import plot_chart

def run_backtest(args):
    """
    Runs a backtest of the trading strategy over historical data.
    """
    config = load_config(args.config)
    if not config:
        log.error("Backtester cannot run without a valid configuration.")
        return

    # --- 1. Load and Prepare Data ---
    csv_path = config.get('data_settings', {}).get('csv_file_path')
    df = fetch_data_from_csv(csv_path)
    if df.empty:
        return

    df_with_indicators = add_indicators(df.copy())

    # --- 2. Initialize Backtest State ---
    risk_manager = RiskManager(max_stop_losses_per_day=config['risk_management']['max_stop_losses_per_day'])
    trade_log = []
    active_trade = None
    macd_window = config['trading_parameters']['macd_confirmation_window']

    log.info("Starting backtest simulation...")

    # --- 3. Simulation Loop ---
    # Loop up to the second to last candle to allow for entry on the next candle's open
    for i in range(1, len(df_with_indicators) - 1):
        current_candle = df_with_indicators.iloc[i]

        risk_manager.reset_if_new_day(current_candle.name.date())

        # --- Exit Logic ---
        if active_trade:
            exit_reason = None
            exit_price = None

            if active_trade['signal_type'] == 'CALL' and current_candle['low'] <= active_trade['stop_loss']:
                exit_reason = 'STOP_LOSS'
                exit_price = active_trade['stop_loss']
            elif active_trade['signal_type'] == 'PUT' and current_candle['high'] >= active_trade['stop_loss']:
                exit_reason = 'STOP_LOSS'
                exit_price = active_trade['stop_loss']

            if exit_reason:
                trade_result = {
                    **active_trade,
                    'exit_time': current_candle.name,
                    'exit_price': exit_price,
                    'exit_reason': exit_reason,
                }
                if trade_result['signal_type'] == 'CALL':
                    trade_result['pnl'] = trade_result['exit_price'] - trade_result['entry_price']
                else: # PUT
                    trade_result['pnl'] = trade_result['entry_price'] - trade_result['exit_price']

                trade_log.append(trade_result)
                log.info(f"Exiting trade: {trade_result}")

                if exit_reason == 'STOP_LOSS':
                    risk_manager.record_stop_loss()

                risk_manager.exit_position()
                active_trade = None

        # --- Entry Logic ---
        if not active_trade and risk_manager.can_trade():
            signal = check_signal_at_candle(df_with_indicators, i, macd_window)
            if signal:
                entry_candle = df_with_indicators.iloc[i + 1]
                signal['entry_time'] = entry_candle.name
                signal['entry_price'] = entry_candle['open']
                # Re-calculate SL based on the actual signal candle, not the entry candle
                signal_candle = df_with_indicators.iloc[i]
                signal['stop_loss'] = calculate_stop_loss(signal['signal_type'], signal_candle)

                active_trade = signal
                risk_manager.enter_position(active_trade)
                log.info(f"Entering trade: {active_trade}")

    log.info("Backtest simulation finished.")

    # --- 4. Generate Report and Chart ---
    if trade_log:
        generate_report(trade_log)
        plot_chart(df_with_indicators, trade_log, chart_filename=args.output)
    else:
        log.info("No trades were executed during the backtest.")


def generate_report(trade_log: list):
    """
    Calculates and prints a performance report from the trade log.
    """
    log.info("Generating backtest performance report...")

    total_trades = len(trade_log)
    if total_trades == 0:
        print("No trades to report.")
        return

    wins = [t for t in trade_log if t['pnl'] > 0]
    losses = [t for t in trade_log if t['pnl'] <= 0]

    num_wins = len(wins)
    num_losses = len(losses)
    win_rate = (num_wins / total_trades) * 100 if total_trades > 0 else 0

    total_pnl = sum(t['pnl'] for t in trade_log)
    avg_win_pnl = sum(t['pnl'] for t in wins) / num_wins if num_wins > 0 else 0
    avg_loss_pnl = sum(t['pnl'] for t in losses) / num_losses if num_losses > 0 else 0

    print("\n--- Backtest Performance Report ---")
    print(f"Total Trades:         {total_trades}")
    print(f"Winning Trades:       {num_wins}")
    print(f"Losing Trades:        {num_losses}")
    print(f"Win Rate:             {win_rate:.2f}%")
    print("-----------------------------------")
    print(f"Total P/L:            {total_pnl:.2f}")
    print(f"Average Winning P/L:  {avg_win_pnl:.2f}")
    print(f"Average Losing P/L:   {avg_loss_pnl:.2f}")
    print("-----------------------------------\n")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Options Trading Bot Backtester")
    parser.add_argument('-c', '--config', type=str, default='options_trading_bot/config/settings.toml', help="Path to the configuration file")
    parser.add_argument('-o', '--output', type=str, default='backtest_chart.png', help="Filename for the output chart")

    args = parser.parse_args()
    run_backtest(args)
