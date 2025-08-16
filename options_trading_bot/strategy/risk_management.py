import pandas as pd
from datetime import datetime
from ..utils.logger import log

class RiskManager:
    """
    Manages trading risk, including daily stop-loss limits and position state.
    """
    def __init__(self, max_stop_losses_per_day=2):
        """
        Initializes the RiskManager.

        Args:
            max_stop_losses_per_day (int): The maximum number of stop-losses allowed in a single day.
        """
        self.max_stop_losses = max_stop_losses_per_day
        self.stop_losses_today = 0
        self.active_position = None
        self.last_trade_date = None
        log.info(f"RiskManager initialized with max {self.max_stop_losses} SL per day.")

    def reset_if_new_day(self, current_candle_date: datetime.date):
        """
        Resets the daily stop-loss counter if the current candle date is a new day.
        This is designed to be called at the start of each iteration in a backtest.
        """
        if self.last_trade_date is None:
            self.last_trade_date = current_candle_date

        if self.last_trade_date != current_candle_date:
            log.info(f"New trading day detected ({current_candle_date}). Resetting daily stop-loss counter.")
            self.stop_losses_today = 0
            self.last_trade_date = current_candle_date

    def can_trade(self) -> bool:
        """
        Checks if a new trade can be placed.
        Note: For live trading, this should be paired with a daily reset mechanism.

        Returns:
            bool: True if trading is allowed, False otherwise.
        """
        if self.active_position:
            log.warning("Cannot place a new trade: a position is already active.")
            return False
        if self.stop_losses_today >= self.max_stop_losses:
            log.warning(f"Cannot place a new trade: daily stop-loss limit ({self.max_stop_losses}) reached.")
            return False
        return True

    def record_stop_loss(self):
        """Records that a stop-loss was hit."""
        self._reset_if_new_day()
        self.stop_losses_today += 1
        log.info(f"Stop-loss recorded. Total for today: {self.stop_losses_today}/{self.max_stop_losses}")

    def enter_position(self, trade_details: dict):
        """
        Records an active position.

        Args:
            trade_details (dict): A dictionary containing details of the trade.
        """
        if self.active_position:
            log.error("Cannot enter a new position, one is already active.")
            return
        self.active_position = trade_details
        self.last_trade_date = datetime.now().date()
        log.info(f"Position entered: {self.active_position}")

    def exit_position(self):
        """Clears the active position."""
        if self.active_position:
            log.info(f"Exiting position: {self.active_position}")
            self.active_position = None
        else:
            log.warning("Attempted to exit position, but none was active.")

    def get_active_position(self) -> dict | None:
        """
        Returns the currently active position.

        Returns:
            dict or None: The active position details, or None if no position is active.
        """
        return self.active_position

def calculate_stop_loss(trade_type: str, candle: pd.Series) -> float:
    """
    Calculates the stop-loss for a trade based on the entry candle.
    - For a CALL, the SL is the low of the candle.
    - For a PUT, the SL is the high of the candle.

    Args:
        trade_type (str): 'CALL' or 'PUT'.
        candle (pd.Series): The data for the entry candle. Must contain 'high' and 'low'.

    Returns:
        float: The calculated stop-loss price.
    """
    if trade_type.upper() == 'CALL':
        return candle['low']
    elif trade_type.upper() == 'PUT':
        return candle['high']
    else:
        log.error(f"Invalid trade type for SL calculation: {trade_type}")
        return 0.0
