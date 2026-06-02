"""
Utility functions for AI-Powered Threat Detection Pipeline
Includes logging, directory creation, and helper functions
"""

import os
import logging
from datetime import datetime
import json
import numpy as np
import pandas as pd
from config import OUTPUT_DIR, MODEL_DIR, ALERTS_DIR, REPORTS_DIR, LOG_FILE, LOG_LEVEL

def setup_logging():
    """Setup logging configuration"""
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(LOG_FILE),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

def create_directories():
    """Create necessary output directories"""
    dirs = [OUTPUT_DIR, MODEL_DIR, ALERTS_DIR, REPORTS_DIR]
    for directory in dirs:
        os.makedirs(directory, exist_ok=True)
        print(f"[OK] Directory created/verified: {directory}")

def get_logger(name):
    """Get a logger instance"""
    return logging.getLogger(name)

def save_model(model, filename):
    """Save trained model to disk"""
    import pickle
    filepath = os.path.join(MODEL_DIR, filename)
    with open(filepath, 'wb') as f:
        pickle.dump(model, f)
    logger = get_logger(__name__)
    logger.info(f"Model saved: {filepath}")
    return filepath

def load_model(filename):
    """Load model from disk"""
    import pickle
    filepath = os.path.join(MODEL_DIR, filename)
    with open(filepath, 'rb') as f:
        model = pickle.load(f)
    logger = get_logger(__name__)
    logger.info(f"Model loaded: {filepath}")
    return model

def save_json(data, filename):
    """Save data to JSON file"""
    filepath = os.path.join(ALERTS_DIR, filename)
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2, default=str)
    return filepath

def load_json(filename):
    """Load data from JSON file"""
    filepath = os.path.join(ALERTS_DIR, filename)
    with open(filepath, 'r') as f:
        data = json.load(f)
    return data

def timestamp_now():
    """Get current timestamp"""
    return datetime.now().isoformat()

def safe_divide(numerator, denominator, default=0):
    """Safely divide two numbers"""
    if denominator == 0:
        return default
    return numerator / denominator

def normalize_score(score, min_val=0, max_val=1):
    """Normalize a score to [0, 1] range"""
    if max_val == min_val:
        return 0.5
    return (score - min_val) / (max_val - min_val)

def check_dataset_exists(filepath):
    """Check if dataset file exists"""
    if os.path.exists(filepath):
        size_mb = os.path.getsize(filepath) / (1024 * 1024)
        print(f"[FOUND] Dataset found: {filepath} ({size_mb:.2f} MB)")
        return True
    else:
        print(f"[NOT FOUND] Dataset not found: {filepath}")
        print(f"  Download from: https://www.unb.ca/cic/datasets/ids-2017.html")
        return False
