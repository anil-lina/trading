import toml
import time
from utils import fetch_data
from strategy import logic
from strategy.risk_management import RiskManager
from utils.logger import logger

def run_bot():
    """
    Main function to run the trading bot.
    """
    # Load configuration
    try:
        with open("config/settings.toml", "r") as f:
            config = toml.load(f)
    except FileNotFoundError:
        logger.error("Config file not found. Please ensure 'config/settings.toml' exists.")
        return

    # Initialize Risk Manager
    risk_manager = RiskManager(max_sl_hits_per_day=config['trading']['MAX_SL_HITS_PER_DAY'])

    # --- Simulation Setup ---
    # For this example, we'll use a CSV file and simulate ticks.
    # In a live scenario, this would be a loop connected to a WebSocket or periodic API calls.

    # Load the entire dataset for simulation
    data = fetch_data.fetch_csv_data("dummy_data.csv")
    if data.empty:
        logger.error("Could not load data for simulation.")
        return

    logger.info("Starting trading simulation...")

    active_trade = None

    # Simulate iterating through each candle in the historical data
    for i in range(len(data)):
        # In each iteration, we consider data up to the current point
        current_data_slice = data.iloc[:i+1].tail(config['trading']['LOOKBACK_PERIOD'])

        # Skip if not enough data for indicators
        if len(current_data_slice) < config['trading']['LOOKBACK_PERIOD']:
            continue

        # 1. Check if a new trade is allowed
        if not risk_manager.is_trading_allowed():
            logger.warning("Daily SL limit reached. Halting trading for the day.")
            break # Exit simulation for the day

        # 2. Check if there is an active trade
        if active_trade:
            # Simple simulation of checking SL
            current_price = current_data_slice['Close'].iloc[-1]
            if active_trade['type'] == 'CALL' and current_price <= active_trade['stop_loss']:
                logger.info(f"SL hit for CALL trade at price {current_price}")
                risk_manager.record_sl_hit()
                active_trade = None
            elif active_trade['type'] == 'PUT' and current_price >= active_trade['stop_loss']:
                logger.info(f"SL hit for PUT trade at price {current_price}")
                risk_manager.record_sl_hit()
                active_trade = None
            continue # Move to the next candle

        # 3. If no active trade, scan for a new signal
        signals = logic.analyze_data(current_data_slice, config)

        if signals:
            # For simplicity, take the first signal and ignore others until the trade is closed
            signal = signals[0]

            # 4. Calculate Stop Loss
            is_call = signal['type'] == 'CALL'
            stop_loss = risk_manager.calculate_stop_loss(
                entry_price=signal['entry_price'],
                atr=signal['atr_at_entry'],
                sl_multiplier=config['trading']['STOP_LOSS_ATR_MULTIPLIER'],
                is_call=is_call
            )

            # 5. "Place" the trade
            active_trade = {
                "type": signal['type'],
                "entry_price": signal['entry_price'],
                "stop_loss": stop_loss,
                "timestamp": signal['timestamp']
            }
            logger.info(f"Entering {active_trade['type']} trade at {active_trade['entry_price']:.2f} with SL at {active_trade['stop_loss']:.2f}")

        # Simulate time passing
        # time.sleep(1) # In a real bot, the loop would be driven by market data events

    logger.info("Trading simulation finished.")

if __name__ == "__main__":
    run_bot()
