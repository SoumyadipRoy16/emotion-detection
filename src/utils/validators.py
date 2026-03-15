"""
Validators for input validation
"""

import os
from pathlib import Path
from src.config import MAX_VIDEO_SIZE_MB, MAX_IMAGE_SIZE_MB
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


def validate_image_file(file_path):
    """
    Validate image file
    
    Args:
        file_path: Path to image file
        
    Returns:
        tuple: (is_valid, error_message)
    """
    try:
        path = Path(file_path)
        
        # Check existence
        if not path.exists():
            return False, "File does not exist"
        
        # Check size
        size_mb = path.stat().st_size / (1024 * 1024)
        if size_mb > MAX_IMAGE_SIZE_MB:
            return False, f"File size exceeds {MAX_IMAGE_SIZE_MB}MB limit"
        
        # Check extension
        valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.gif'}
        if path.suffix.lower() not in valid_extensions:
            return False, "Invalid image format"
        
        return True, "Valid"
        
    except Exception as e:
        return False, str(e)


def validate_video_file(file_path):
    """
    Validate video file
    
    Args:
        file_path: Path to video file
        
    Returns:
        tuple: (is_valid, error_message)
    """
    try:
        path = Path(file_path)
        
        # Check existence
        if not path.exists():
            return False, "File does not exist"
        
        # Check size
        size_mb = path.stat().st_size / (1024 * 1024)
        if size_mb > MAX_VIDEO_SIZE_MB:
            return False, f"File size exceeds {MAX_VIDEO_SIZE_MB}MB limit"
        
        # Check extension
        valid_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv'}
        if path.suffix.lower() not in valid_extensions:
            return False, "Invalid video format"
        
        return True, "Valid"
        
    except Exception as e:
        return False, str(e)


def validate_emotion_prediction(prediction):
    """
    Validate emotion prediction result
    
    Args:
        prediction: Prediction dictionary
        
    Returns:
        bool: True if valid
    """
    required_keys = {"emotion", "confidence", "all_predictions"}
    
    if not all(key in prediction for key in required_keys):
        return False
    
    if not isinstance(prediction["confidence"], (int, float)):
        return False
    
    if not 0 <= prediction["confidence"] <= 1:
        return False
    
    return True
