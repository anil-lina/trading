import pandas as pd
import mplfinance as mpf
from ..utils.logger import log

def plot_chart(df: pd.DataFrame, trade_log: list, chart_filename: str = 'trade_chart.png'):
    """
    Generates and saves a candlestick chart with trade executions and indicators.

    Args:
        df (pd.DataFrame): The DataFrame with OHLCV and indicator data.
        trade_log (list): A list of dictionaries, where each dictionary is a completed trade.
        chart_filename (str): The path to save the chart image to.
    """
    log.info(f"Generating chart for {len(trade_log)} trades. Saving to {chart_filename}...")

    # Ensure the index is a DatetimeIndex
    if not isinstance(df.index, pd.DatetimeIndex):
        log.error("DataFrame index must be a DatetimeIndex for plotting.")
        return

    # Create a list of additional plots (for HMA)
    # Ensure HMA_14 column exists
    if 'HMA_14' not in df.columns:
        log.error("HMA_14 column not found in DataFrame. Cannot plot indicator.")
        return

    ap = [
        mpf.make_addplot(df['HMA_14'], color='purple', width=0.7)
    ]

    # Create lists to hold marker data
    entry_markers = []
    exit_markers = []
    sl_lines = []

    for trade in trade_log:
        try:
            entry_time = trade['entry_time']
            exit_time = trade['exit_time']

            # Get the index location for the entry time
            entry_idx = df.index.get_loc(entry_time)

            # Determine marker style based on trade type
            if trade['signal_type'] == 'CALL':
                entry_marker_style = '^' # Triangle up
                entry_marker_color = 'g' # Green
            else: # PUT
                entry_marker_style = 'v' # Triangle down
                entry_marker_color = 'r' # Red

            # Add entry marker data
            entry_markers.extend([
                (entry_time, trade['entry_price'], entry_marker_style, entry_marker_color, 150)
            ])

            # Add exit marker data
            exit_markers.extend([
                (exit_time, trade['exit_price'], 'x', 'k', 150) # Black 'x' for exit
            ])

            # Add stop-loss line data
            sl_start_idx = entry_idx
            sl_end_idx = df.index.get_loc(exit_time)
            sl_price = trade['stop_loss']

            # Create a sequence for the horizontal line
            sl_line_data = [(df.index[i], sl_price) for i in range(sl_start_idx, sl_end_idx + 1)]
            sl_lines.append(sl_line_data)

        except KeyError as e:
            log.error(f"Trade dictionary is missing key: {e}")
        except Exception as e:
            log.error(f"An error occurred while processing a trade for plotting: {e}")

    # Create scatter plots for markers
    if entry_markers:
        entry_times, entry_prices, entry_styles, entry_colors, entry_sizes = zip(*entry_markers)
        ap.append(mpf.make_addplot(pd.Series(entry_prices, index=entry_times), type='scatter',
                                   marker=entry_styles[0], color=entry_colors[0], s=entry_sizes[0]))

    if exit_markers:
        exit_times, exit_prices, exit_styles, exit_colors, exit_sizes = zip(*exit_markers)
        ap.append(mpf.make_addplot(pd.Series(exit_prices, index=exit_times), type='scatter',
                                   marker=exit_styles[0], color=exit_colors[0], s=exit_sizes[0]))

    # Plot the chart
    try:
        mpf.plot(df,
                 type='candle',
                 style='charles',
                 title='Trade Backtest Visualization',
                 ylabel='Price',
                 addplot=ap,
                 alines=dict(alines=sl_lines, colors='b', linestyle='--'),
                 figsize=(15, 7),
                 savefig=chart_filename)
        log.info("Chart saved successfully.")
    except Exception as e:
        log.error(f"Failed to plot or save chart: {e}")
