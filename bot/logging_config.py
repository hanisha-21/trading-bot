import logging
import os

def setup_logging():
    """Sets up unified logging to both an isolated file and the console."""
    log_format = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    
    # Automatically handle folder setup
    os.makedirs("logs", exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format=log_format,
        handlers=[
            logging.FileHandler("logs/trading_bot.log"),
            logging.StreamHandler()
        ]
    )
    # Silence third-party network pool status updates
    logging.getLogger("urllib3").setLevel(logging.WARNING)