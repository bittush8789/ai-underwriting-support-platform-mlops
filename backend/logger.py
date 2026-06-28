import os
import logging
from logging.handlers import RotatingFileHandler

# Configure logger
logger = logging.getLogger("underwriting_platform")
logger.setLevel(logging.INFO)

# Create formatters
formatter = logging.Formatter('[%(asctime)s] %(levelname)s - %(message)s')

# Console Handler
console_handler = logging.StreamHandler()
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)

# File Handler
log_dir = "data/processed"
os.makedirs(log_dir, exist_ok=True)
log_file_path = os.path.join(log_dir, "underwriting_system.log")

try:
    file_handler = RotatingFileHandler(log_file_path, maxBytes=10*1024*1024, backupCount=5)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
except Exception as e:
    logger.error(f"Failed to initialize file logging: {e}")
