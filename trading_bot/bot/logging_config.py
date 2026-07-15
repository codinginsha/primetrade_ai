"""
Centralized logging configuration for the trading bot.
Configures rotating file logs in the logs/ directory.
"""

import os
import logging
from logging.handlers import RotatingFileHandler

def setup_logging() -> logging.Logger:
    """
    Sets up the logger with a RotatingFileHandler.
    Creates the logs directory if it does not exist.
    """
    logger = logging.getLogger("trading_bot")
    
    # Avoid duplicate handlers if setup is called multiple times
    if logger.handlers:
        return logger
        
    logger.setLevel(logging.DEBUG)
    
    # Find project root to create logs folder
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(current_dir)
    logs_dir = os.path.join(project_root, "logs")
    
    if not os.path.exists(logs_dir):
        os.makedirs(logs_dir, exist_ok=True)
        
    log_file = os.path.join(logs_dir, "trading_bot.log")
    
    # 5 MB max size, 5 backups
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=5 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8"
    )
    
    # Formatter: Timestamp, Level, Logger, Message
    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.DEBUG)
    
    logger.addHandler(file_handler)
    
    # Suppress noise from third-party libraries (urllib3, binance)
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("binance").setLevel(logging.WARNING)
    
    return logger

# Initialize the logger instance
logger = setup_logging()
