import pandas as pd
import mplfinance as mpf
from utils.logger import logger

def plot_results(df: pd.DataFrame, trades: list, config: dict, output_path: str = "backtest_results.png"):
    """
    Generates and saves a plot of the backtest results, including indicators and trades.

    Args:
        df (pd.DataFrame): The OHLCV data with indicators.
        trades (list): A list of dictionaries, where each dictionary represents a completed trade.
        config (dict): The configuration dictionary.
        output_path (str): The path to save the output plot.
    """
    if df.empty:
        logger.warning("Dataframe for plotting is empty. Skipping plot generation.")
        return

    logger.info(f"Generating plot of backtest results...")

    # 1. Prepare additional plots (HMA, MACD)
    hma_plot = mpf.make_addplot(df['HMA'], color='purple', width=0.7)
    macd_line_plot = mpf.make_addplot(df['MACD_line'], panel=1, color='blue', width=0.7, ylabel='MACD')
    signal_line_plot = mpf.make_addplot(df['Signal_line'], panel=1, color='orange', width=0.7)

    # Color MACD histogram
    histogram_colors = ['g' if val >= 0 else 'r' for val in df['MACD_histogram']]
    macd_hist_plot = mpf.make_addplot(df['MACD_histogram'], type='bar', panel=1, color=histogram_colors)

    add_plots = [hma_plot, macd_line_plot, signal_line_plot, macd_hist_plot]

    # 2. Prepare trade markers
    buy_markers = []
    sell_markers = []
    for trade in trades:
        if trade['type'] == 'CALL':
            # Entry marker
            buy_markers.append((trade['entry_time'], trade['entry_price'] * 0.98)) # Below the candle
            # Exit marker
            sell_markers.append((trade['exit_time'], trade['exit_price'] * 1.02)) # Above the candle
        elif trade['type'] == 'PUT':
            # Entry marker
            sell_markers.append((trade['entry_time'], trade['entry_price'] * 1.02)) # Above the candle
            # Exit marker
            buy_markers.append((trade['exit_time'], trade['exit_price'] * 0.98)) # Below the candle

    # Add trade markers to the add_plots list if they exist
    if buy_markers:
        buy_plot = mpf.make_addplot(pd.Series([p[1] for p in buy_markers], index=[p[0] for p in buy_markers]),
                                    type='scatter', marker='^', color='lime', markersize=100)
        add_plots.append(buy_plot)
    if sell_markers:
        sell_plot = mpf.make_addplot(pd.Series([p[1] for p in sell_markers], index=[p[0] for p in sell_markers]),
                                     type='scatter', marker='v', color='red', markersize=100)
        add_plots.append(sell_plot)

    # 3. Generate and save the plot
    try:
        mpf.plot(df,
                 type='candle',
                 style='charles',
                 title=f"{config['trading']['TICKER_NAME']} Backtest Results",
                 ylabel='Price ($)',
                 addplot=add_plots,
                 panel_ratios=(3, 1), # Main panel is 3x larger than the MACD panel
                 figscale=1.5,
                 savefig=dict(fname=output_path, dpi=300, pad_inches=0.25)
                )
        logger.info(f"Backtest plot saved to {output_path}")
    except Exception as e:
        logger.error(f"Failed to generate plot: {e}")
