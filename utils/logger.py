import logging
import sys

def setup_logger():
    """Set up a logger that logs to both console and a file."""
    logger = logging.getLogger("trading_bot")
    logger.setLevel(logging.INFO)

    # Prevent adding duplicate handlers if the logger is already configured
    if logger.hasHandlers():
        return logger

    # Formatter
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

    # Console Handler
    stdout_handler = logging.StreamHandler(sys.stdout)
    stdout_handler.setFormatter(formatter)
    logger.addHandler(stdout_handler)

    # File Handler
    file_handler = logging.FileHandler("trading_bot.log")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger

logger = setup_logger()
