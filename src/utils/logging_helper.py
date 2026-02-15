"""
Logging Utility
Standardized logging for the Enterprise Analytics Platform
"""
import logging
import colorlog
import sys

def get_logger(name: str):
    """Returns a colorized logger instance"""
    logger = logging.getLogger(name)
    
    if logger.hasHandlers():
        return logger
        
    handler = colorlog.StreamHandler(sys.stdout)
    handler.setFormatter(colorlog.ColoredFormatter(
        '%(log_color)s%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        log_colors={
            'DEBUG': 'cyan',
            'INFO': 'green',
            'WARNING': 'yellow',
            'ERROR': 'red',
            'CRITICAL': 'red,bg_white',
        }
    ))
    
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    return logger
