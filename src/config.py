"""
Configuration module for Emotion Detection System
Contains all constants, paths, and configuration parameters
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ============================================================================
# PROJECT ROOT & PATHS
# ============================================================================
PROJECT_ROOT = Path(__file__).parent.parent
SRC_DIR = PROJECT_ROOT / "src"
ASSETS_DIR = PROJECT_ROOT / "assets"
MODELS_DIR = ASSETS_DIR / "models"
DATABASE_DIR = PROJECT_ROOT / "data"
LOGS_DIR = PROJECT_ROOT / "logs"

# Create required directories
DATABASE_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)
MODELS_DIR.mkdir(exist_ok=True)

# ============================================================================
# MODEL CONFIGURATION
# ============================================================================
# Emotion Detection Model
EMOTION_MODEL_PATH = str(MODELS_DIR / "emotion_model.h5")
HF_EMOTION_MODEL_ID = os.getenv("HF_EMOTION_MODEL_ID", "trpakov/vit-face-expression")
HF_CACHE_DIR = os.getenv("HF_CACHE_DIR", str(MODELS_DIR / "huggingface"))
EMOTION_CLASSES = [
    "Angry",
    "Disgusted",
    "Fearful",
    "Happy",
    "Neutral",
    "Sad",
    "Surprised"
]
NUM_EMOTIONS = len(EMOTION_CLASSES)

# Face Detection Model (using MediaPipe)
FACE_DETECTION_CONFIDENCE = 0.5
FACE_DETECTION_MODEL = "mediapipe"  # Options: "mediapipe", "haar_cascade"

# Image Input Size
IMAGE_SIZE = (48, 48)  # For emotion model
DETECTION_IMAGE_SIZE = (224, 224)  # For preprocessing

# ============================================================================
# CAMERA CONFIGURATION
# ============================================================================
CAMERA_SETTINGS = {
    "resolution": (1280, 720),
    "fps": 30,
    "device_index": 0,
    "flip_horizontal": True,
    "flip_vertical": False,
}

# Face Detection Frame Interval
FACE_DETECTION_INTERVAL = 1  # Process every nth frame

# ============================================================================
# EMOTION COLOR MAPPING (for visualization)
# ============================================================================
EMOTION_COLORS = {
    "Angry": "#FF4444",
    "Disgusted": "#FF9944",
    "Fearful": "#9944FF",
    "Happy": "#44FF44",
    "Neutral": "#CCCCCC",
    "Sad": "#4444FF",
    "Surprised": "#FFFF44",
}

EMOTION_EMOJIS = {
    "Angry": "😠",
    "Disgusted": "🤢",
    "Fearful": "😨",
    "Happy": "😊",
    "Neutral": "😐",
    "Sad": "😢",
    "Surprised": "😮",
}

# ============================================================================
# DATABASE CONFIGURATION
# ============================================================================
DB_TYPE = os.getenv("DB_TYPE", "sqlite")  # Options: "sqlite", "postgresql"
DB_PATH = str(DATABASE_DIR / "emotion_detection.db")

if DB_TYPE == "postgresql":
    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        "postgresql://user:password@localhost:5432/emotion_detection"
    )
else:
    DATABASE_URL = f"sqlite:///{DB_PATH}"

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_FILE = str(LOGS_DIR / "app.log")

# ============================================================================
# STREAMLIT CONFIGURATION
# ============================================================================
STREAMLIT_CONFIG = {
    "page_title": "Emotion Detection System",
    "page_icon": "😊",
    "layout": "wide",
    "initial_sidebar_state": "expanded",
}

# ============================================================================
# PROCESSING CONFIGURATION
# ============================================================================
CONFIDENCE_THRESHOLD = 0.5
SMOOTHING_WINDOW = 5  # For emotion smoothing

# ============================================================================
# ADVANCED FEATURES
# ============================================================================
ENABLE_ANALYTICS = True
ENABLE_EXPORT = True
ENABLE_MULTI_FACE_TRACKING = True
ENABLE_EMOTION_HISTORY = True
ENABLE_REAL_TIME_STATS = True

# ============================================================================
# PERFORMANCE SETTINGS
# ============================================================================
MAX_FACES_PER_FRAME = 10
EMOTION_DETECTION_BATCH_SIZE = 1
GPU_MEMORY_FRACTION = 0.3  # Adjust based on GPU memory

# ============================================================================
# API CONFIGURATION (for future API integration)
# ============================================================================
API_HOST = os.getenv("API_HOST", "localhost")
API_PORT = int(os.getenv("API_PORT", 8000))
API_DEBUG = os.getenv("API_DEBUG", "False").lower() == "true"

# ============================================================================
# APPLICATION LIMITS
# ============================================================================
MAX_VIDEO_SIZE_MB = 500
MAX_IMAGE_SIZE_MB = 50
SESSION_TIMEOUT_MINUTES = 30

# ============================================================================
# EMOTION STATISTICS
# ============================================================================
EMOTION_STATS_AGGREGATION = "second"  # Options: "frame", "second", "minute"
STATS_UPDATE_INTERVAL = 1  # seconds

print("Configuration loaded successfully")
