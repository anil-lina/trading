import unittest
import pandas as pd
from options_trading_bot.utils.fetch_data import fetch_data_from_csv
from options_trading_bot.indicators.custom_indicators import add_indicators

class TestIndicators(unittest.TestCase):
    """
    Unit tests for the custom indicators module.
    """
    @classmethod
    def setUpClass(cls):
        """Load sample data once for all tests."""
        cls.df = fetch_data_from_csv('options_trading_bot/data/sample_data.csv')
        # We need a deep copy for tests that modify the dataframe
        cls.df_with_indicators = add_indicators(cls.df.copy())

    def test_data_loading(self):
        """Test that the sample data is loaded correctly."""
        self.assertIsNotNone(self.df)
        self.assertFalse(self.df.empty)

    def test_add_indicators(self):
        """
        Test that indicators are added to the DataFrame.
        """
        self.assertIn('HMA_14', self.df_with_indicators.columns)
        self.assertIn('MACD_12_26_9', self.df_with_indicators.columns)
        self.assertIn('MACDs_12_26_9', self.df_with_indicators.columns)
        self.assertIn('MACDh_12_26_9', self.df_with_indicators.columns)
        self.assertIn('ATRr_14', self.df_with_indicators.columns)

    def test_no_nan_values(self):
        """
        Test that there are no NaN values after adding indicators
        because the function is supposed to drop them.
        """
        self.assertFalse(self.df_with_indicators.isnull().values.any())

    def test_dataframe_shape_after_indicators(self):
        """
        Test that the shape of the DataFrame is smaller after adding
        indicators and dropping NaN values.
        """
        self.assertTrue(len(self.df_with_indicators) < len(self.df))

if __name__ == '__main__':
    unittest.main()
