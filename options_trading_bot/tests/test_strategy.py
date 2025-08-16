import unittest
import pandas as pd
from datetime import datetime

from options_trading_bot.strategy.risk_management import RiskManager, calculate_stop_loss
from options_trading_bot.strategy.logic import find_trade_signal
from options_trading_bot.indicators.custom_indicators import add_indicators

class TestStrategy(unittest.TestCase):
    """
    Unit tests for the strategy logic and risk management.
    """
    @classmethod
    def setUpClass(cls):
        """Set up a sample DataFrame for testing."""
        # Load a real dataset to ensure indicators are calculated properly
        full_df = pd.read_csv('options_trading_bot/data/sample_data.csv', index_col='date', parse_dates=True)
        cls.df_with_indicators = add_indicators(full_df)

    def test_calculate_stop_loss(self):
        """Test the stop loss calculation."""
        candle = pd.Series({'high': 110, 'low': 100})
        sl_call = calculate_stop_loss('CALL', candle)
        sl_put = calculate_stop_loss('PUT', candle)
        self.assertEqual(sl_call, 100)
        self.assertEqual(sl_put, 110)

    def test_find_signals_on_real_data(self):
        """
        Test the signal finding logic with a larger, real dataset.
        This is more of an integration test to see if it finds anything.
        """
        signal = find_trade_signal(self.df_with_indicators)
        self.assertTrue(isinstance(signal, dict) or signal is None)

    def test_no_signal_scenario(self):
        """Test a scenario where no signal should be generated."""
        df = self.df_with_indicators.copy()
        # Make sure no cross happens in the last few candles
        df['HMA_14'] = df['close'] + 10 # HMA is always above close
        signal = find_trade_signal(df)
        self.assertIsNone(signal)

    def test_call_signal_scenario(self):
        """Test a scenario specifically crafted to generate a CALL signal."""
        df = self.df_with_indicators.copy()
        # Force a CALL signal on the last available candle
        # Last row is at index -1, previous is at -2

        # 1. Force HMA crossover
        df.iloc[-2, df.columns.get_loc('close')] = 99
        df.iloc[-2, df.columns.get_loc('HMA_14')] = 100 # prev_close < prev_hma
        df.iloc[-1, df.columns.get_loc('close')] = 101
        df.iloc[-1, df.columns.get_loc('HMA_14')] = 100 # curr_close > curr_hma

        # 2. Force MACD confirmation
        df.iloc[-1, df.columns.get_loc('MACD_12_26_9')] = 10
        df.iloc[-1, df.columns.get_loc('MACDs_12_26_9')] = 9 # MACD > Signal

        signal = find_trade_signal(df)
        self.assertIsNotNone(signal)
        self.assertEqual(signal['signal_type'], 'CALL')
        self.assertEqual(signal['entry_price'], 101)

    def test_put_signal_scenario(self):
        """Test a scenario specifically crafted to generate a PUT signal."""
        df = self.df_with_indicators.copy()
        # Force a PUT signal on the last available candle

        # 1. Force HMA crossover
        df.iloc[-2, df.columns.get_loc('close')] = 101
        df.iloc[-2, df.columns.get_loc('HMA_14')] = 100 # prev_close > prev_hma
        df.iloc[-1, df.columns.get_loc('close')] = 99
        df.iloc[-1, df.columns.get_loc('HMA_14')] = 100 # curr_close < curr_hma

        # 2. Force MACD confirmation
        df.iloc[-1, df.columns.get_loc('MACD_12_26_9')] = 9
        df.iloc[-1, df.columns.get_loc('MACDs_12_26_9')] = 10 # MACD < Signal

        signal = find_trade_signal(df)
        self.assertIsNotNone(signal)
        self.assertEqual(signal['signal_type'], 'PUT')
        self.assertEqual(signal['entry_price'], 99)


class TestRiskManager(unittest.TestCase):

    def setUp(self):
        """Set up a new RiskManager for each test."""
        self.rm = RiskManager(max_stop_losses_per_day=2)

    def test_initial_state(self):
        """Test the initial state of the RiskManager."""
        self.assertTrue(self.rm.can_trade())

    def test_stop_loss_limit(self):
        """Test the daily stop-loss limit."""
        self.rm.record_stop_loss()
        self.rm.record_stop_loss()
        self.assertFalse(self.rm.can_trade())

    def test_active_position(self):
        """Test that no new trades can be made when a position is active."""
        self.rm.enter_position({'signal_type': 'CALL'})
        self.assertFalse(self.rm.can_trade())
        self.rm.exit_position()
        self.assertTrue(self.rm.can_trade())

    def test_daily_reset(self):
        """Test that the stop-loss counter resets on a new day."""
        self.rm.record_stop_loss()
        self.rm.record_stop_loss()
        self.assertFalse(self.rm.can_trade())

        # Manually set the last trade date to yesterday
        from datetime import timedelta
        self.rm.last_trade_date = datetime.now().date() - timedelta(days=1)

        self.assertTrue(self.rm.can_trade())
        self.assertEqual(self.rm.stop_losses_today, 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
