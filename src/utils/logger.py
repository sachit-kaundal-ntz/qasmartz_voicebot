import logging
import os

# Create logs directory if not exists
LOG_DIR = "logs"
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

# Configure logging
LOG_FILE = os.path.join(LOG_DIR, "app.log")

logging.basicConfig(
    level=logging.INFO,  # Set to DEBUG for more detailed logs
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),  # Log to a file
        logging.StreamHandler()  # Log to console
    ]
)

# Get a logger instance
logger = logging.getLogger("FastAPI-Logger")

def log_info(message: str):
    logger.info(message)

def log_error(message: str):
    logger.error(message, exc_info=True)

def log_debug(message: str):
    logger.debug(message)

