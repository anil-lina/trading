from datetime import date
from utils.logger import logger

class RiskManager:
    """
    Manages risk for the trading bot, including stop-loss and daily loss limits.
    """
    def __init__(self, max_sl_hits_per_day: int):
        """
        Initializes the RiskManager.

        Args:
            max_sl_hits_per_day (int): The maximum number of stop-loss hits allowed per day.
        """
        self.max_sl_hits_per_day = max_sl_hits_per_day
        self.sl_hits_today = 0
        self.last_trade_date = None

    def _reset_daily_counter(self):
        """Resets the daily stop-loss counter if a new day has started."""
        today = date.today()
        if self.last_trade_date != today:
            logger.info(f"New trading day ({today}). Resetting SL counter.")
            self.sl_hits_today = 0
            self.last_trade_date = today

    def is_trading_allowed(self) -> bool:
        """
        Checks if trading is allowed based on the number of stop-losses hit today.

        Returns:
            bool: True if trading is allowed, False otherwise.
        """
        self._reset_daily_counter()
        if self.sl_hits_today >= self.max_sl_hits_per_day:
            logger.warning(f"Trading blocked for today. {self.sl_hits_today} stop-losses hit.")
            return False
        return True

    def record_sl_hit(self):
        """Records a stop-loss hit for the current day."""
        self._reset_daily_counter()
        self.sl_hits_today += 1
        self.last_trade_date = date.today()
        logger.info(f"Stop-loss hit recorded. Total SL hits today: {self.sl_hits_today}")

    def calculate_stop_loss(self, entry_price: float, atr: float, sl_multiplier: float, is_call: bool) -> float:
        """
        Calculates the stop-loss price.

        For a CALL option, the SL is below the entry price.
        For a PUT option, the SL is above the entry price.

        Args:
            entry_price (float): The entry price of the trade.
            atr (float): The ATR value at the time of entry.
            sl_multiplier (float): The multiplier for the ATR to determine the SL distance.
            is_call (bool): True if the trade is a call option, False for a put option.

        Returns:
            float: The calculated stop-loss price.
        """
        if is_call:
            stop_loss = entry_price - (atr * sl_multiplier)
        else:
            stop_loss = entry_price + (atr * sl_multiplier)

        return stop_loss

    def get_sl_hits_today(self) -> int:
        """Returns the number of SL hits for the current day."""
        self._reset_daily_counter()
        return self.sl_hits_today
