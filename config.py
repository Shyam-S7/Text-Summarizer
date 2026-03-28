import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent

# Data directory for storing summaries
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

# Summaries JSON file path
SUMMARIES_FILE = DATA_DIR / "summaries.json"

# Model configuration
MODEL_NAME = "t5-small"  # Ultra-lightweight model (~240MB)
MAX_INPUT_LENGTH = 512  
MIN_SUMMARY_LENGTH = 40  
MAX_SUMMARY_LENGTH = 450  
SUMMARY_RATIO = 0.25  

# API configuration
API_HOST = "0.0.0.0"
API_PORT = 8000

# OCR configuration (especially for Windows)
# Set your Tesseract path here if it's not in PATH
TESSERACT_CMD = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# Logging configuration
import logging
LOG_LEVEL = logging.INFO
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
logging.basicConfig(level=LOG_LEVEL, format=LOG_FORMAT)

