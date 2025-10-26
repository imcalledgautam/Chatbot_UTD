"""
Logger - Logging utilities
"""
import logging
import sys
from pathlib import Path
from datetime import datetime


def setup_logger(name: str = "genai_test_platform", log_file: str = None, level=logging.INFO):
    """Setup logger with console and file handlers"""
    
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    logger.handlers = []
    
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


logger = setup_logger()


if __name__ == "__main__":
    test_logger = setup_logger("test", "storage/logs/test.log")
    test_logger.info("Test log message")
    test_logger.warning("Test warning")
    test_logger.error("Test error")
