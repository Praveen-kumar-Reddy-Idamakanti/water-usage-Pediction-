"""
Logging Configuration
"""

import logging
import sys
from pathlib import Path


def setup_logging():
    """Setup logging configuration"""
    
    # Create logs directory if it doesn't exist
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # Configure logging format
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Configure root logger with higher level to reduce noise
    logging.basicConfig(
        level=logging.WARNING,  # Changed from INFO to WARNING
        format=log_format,
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler(log_dir / "app.log"),
        ]
    )
    
    # Suppress specific noisy loggers
    logging.getLogger("watchfiles.main").setLevel(logging.CRITICAL)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.error").setLevel(logging.INFO)
    
    # Keep our application logs at INFO level
    app_logger = logging.getLogger("app")
    app_logger.setLevel(logging.INFO)
    api_logger = logging.getLogger("api")
    api_logger.setLevel(logging.INFO)
    services_logger = logging.getLogger("services")
    services_logger.setLevel(logging.INFO)
    
    # Create logger
    logger = logging.getLogger(__name__)
    
    return logger
