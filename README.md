---
title: Emotion Detection System
emoji: 😊
colorFrom: purple
colorTo: indigo
sdk: streamlit
sdk_version: "1.43.2"
app_file: app.py
pinned: false
python_version: "3.11"
---

# Emotion Detection System

> *Professional-grade Real-time Facial Emotion Recognition with Streamlit and Deep Learning*

## 🎯 Overview

A production-ready emotion detection system that performs real-time facial emotion recognition using:
- **Pretrained TensorFlow/Keras model** for emotion classification
- **MediaPipe** for robust face detection
- **Streamlit** for interactive web interface
- **Live webcam** and **batch processing** support
- **SQLite/PostgreSQL** for analytics and history
- **Multi-face detection** and tracking

### Supported Emotions
😠 Angry | 🤢 Disgusted | 😨 Fearful | 😊 Happy | 😐 Neutral | 😢 Sad | 😮 Surprised

---

## ✨ Key Features

### Core Features
- ✅ **Live Camera Detection** - Real-time emotion detection from webcam
- ✅ **Image Analysis** - Single or batch image emotion analysis
- ✅ **Video Processing** - Frame-by-frame emotion analysis for video files
- ✅ **Analytics Dashboard** - Comprehensive statistics and reporting
- ✅ **Multi-face Support** - Detect emotions for multiple people simultaneously
- ✅ **Database Integration** - Store and retrieve emotion history
- ✅ **Export Functionality** - CSV, JSON, and text report generation

### Advanced Features
- 🚀 **Real-time Statistics** - Live emotion trends and metrics
- 📊 **Visual Analytics** - Interactive charts and timelines
- 🎨 **Confidence Visualization** - Emotion prediction confidence bars
- 💾 **Persistent Storage** - SQLite/PostgreSQL support
- 🔐 **Production-Ready** - Error handling, logging, validation
- ⚡ **Performance Optimized** - Frame skipping, batch processing
- 🎯 **Emotion Smoothing** - Temporal stability via moving averages
- 📈 **Session Tracking** - Unique session IDs and analytics

---

## 📋 System Architecture

```
emotion-detection-system/
├── src/
│   ├── models/
│   │   └── emotion_model.py          # CNN-based emotion classifier
│   ├── processors/
│   │   ├── face_detector.py          # MediaPipe face detection
│   │   └── emotion_analyzer.py       # Combined detection & analysis
│   ├── utils/
│   │   ├── camera.py                 # Real-time camera handler
│   │   ├── canvas.py                 # Visualization utilities
│   │   └── validators.py             # Input validation
│   ├── database/
│   │   └── db_manager.py             # SQLite/PostgreSQL ORM
│   └── config.py                     # Global configuration
├── pages/
│   ├── 1_live_detection.py           # Live webcam page
│   ├── 2_image_analysis.py           # Image upload page
│   ├── 3_video_analysis.py           # Video processing page
│   └── 4_analytics_dashboard.py      # Analytics & reports
├── app.py                            # Main Streamlit app
└── requirements.txt                  # Dependencies
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Webcam (for live detection)
- 4GB RAM minimum
- GPU recommended (CUDA 11.8+ for faster inference)

### Installation

```bash
# 1. Clone or navigate to project
cd emotion-detection-system

# 2. Create virtual environment
python -m venv venv

# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create .env file (optional)
cp .env.example .env
```

### Running the Application

```bash
# Start Streamlit app
streamlit run app.py

# Or run specific page
streamlit run pages/1_live_detection.py
```

The app will open at `http://localhost:8501`

---

## 📖 Usage Guide

### Live Camera Detection
1. Click **"🎥 Live Detection"** in sidebar
2. Configure detection settings (confidence threshold, etc.)
3. Click **"Start Detection"** to begin
4. View real-time emotion predictions and statistics
5. Click **"Stop Detection"** to end session

### Image Analysis
1. Go to **"🖼️ Image Analysis"** page
2. Upload one or multiple images
3. View detected emotions and confidence scores
4. Export results as CSV or view detailed predictions
5. Results automatically saved to database

### Video Processing
1. Navigate to **"🎬 Video Analysis"**
2. Upload a video file (MP4, AVI, MOV, etc.)
3. Adjust sample rate (every nth frame)
4. Wait for analysis to complete
5. View emotion timeline, distribution, and detailed logs
6. Export comprehensive session report

### Analytics Dashboard
1. Open **"📊 Analytics"** page
2. View comprehensive statistics from all sessions
3. Filter by date range and source type
4. Analyze emotion trends over time
5. Export data in multiple formats (CSV, JSON, TXT)

---

## ⚙️ Configuration

Edit `src/config.py` to customize:

```python
# Model settings
EMOTION_CLASSES = ["Angry", "Disgusted", "Fearful", "Happy", "Neutral", "Sad", "Surprised"]
IMAGE_SIZE = (48, 48)
CONFIDENCE_THRESHOLD = 0.5

# Camera settings
CAMERA_SETTINGS = {
    "resolution": (1280, 720),
    "fps": 30,
    "device_index": 0
}

# Database
DB_TYPE = "sqlite"  # or "postgresql"

# Features
ENABLE_ANALYTICS = True
ENABLE_EXPORT = True
ENABLE_MULTI_FACE_TRACKING = True
```

---

## 🗄️ Database Management

### SQLite (Default)
- Automatic database creation
- Located at: `data/emotion_detection.db`
- No additional setup required

### PostgreSQL
```bash
# Set in .env file
DB_TYPE=postgresql
DATABASE_URL=postgresql://user:password@localhost:5432/emotion_detection
```

### Database Tables
- **emotion_records** - Individual emotion detections
- **emotion_statistics** - Aggregated session statistics

---

## 📊 Advanced Features for AI Summit

### 1. **Real-time Multi-face Tracking**
- Track emotions for multiple people simultaneously
- Assign unique IDs to faces across frames
- Visualize emotion changes per person

### 2. **Emotion Dynamics Analysis**
- Temporal emotion patterns and transitions
- Emotion stability/volatility metrics
- State machine for emotion sequences

### 3. **Group Emotion Analysis**
- Average emotion in group settings
- Emotion consensus and diversity metrics
- Heatmaps of emotion distribution

### 4. **Biometric Insights**
- Correlation between emotions and face geometry
- Micro-expression detection
- Gaze direction combined with emotion

### 5. **Advanced Visualization**
- 3D emotion state space visualization
- Real-time confidence heatmaps
- Emotion co-occurrence matrices

### 6. **API Integration**
- REST API for remote emotion detection
- WebSocket support for live streaming
- Batch processing service

### 7. **Model Improvements**
- Transfer learning with custom datasets
- Ensemble models for higher accuracy
- Attention mechanisms for face regions

### 8. **Privacy & Security**
- On-device processing (no cloud upload)
- Face anonymization/blurring
- Local encryption of database

### 9. **Performance Metrics**
- FPS monitoring and optimization
- GPU utilization tracking
- Latency profiling

### 10. **Extended Analytics**
- Emotion-based behavior prediction
- Sentiment trend forecasting
- Comparative analysis across sessions

---

## 🔧 Advanced Setup

### Enable GPU Support
```bash
# For NVIDIA GPUs
pip install tensorflow-gpu[and-cuda]

# For AMD GPUs
pip install tensorflow-rocm
```

### Docker Deployment
```bash
# Build image
docker build -t emotion-detection .

# Run container
docker run -p 8501:8501 emotion-detection
```

### Production Deployment with Gunicorn
```bash
gunicorn -w 4 -b 0.0.0.0:8000 wsgi:app
```

---

## 📈 Performance Optimization

### Frame Skipping
Reduce processing load by analyzing every nth frame:
```python
FACE_DETECTION_INTERVAL = 2  # Process every 2nd frame
```

### Batch Processing
Process multiple images simultaneously:
```python
emotion_model.batch_predict(face_images)
```

### Model Quantization
Use TensorFlow Lite for mobile deployment:
```bash
python -m tensorflow.lite.tfliteconverter --model_file emotion_model.h5
```

---

## 🧪 Testing

```bash
# Run unit tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src

# Run specific test
pytest tests/test_emotion_model.py -v
```

---

## 📚 API Reference

### EmotionModel
```python
from src.models.emotion_model import get_emotion_model

model = get_emotion_model()
result = model.predict(face_image)
# Returns: {"emotion": str, "confidence": float, "all_predictions": dict}
```

### EmotionAnalyzer
```python
from src.processors.emotion_analyzer import get_emotion_analyzer

analyzer = get_emotion_analyzer()
analysis = analyzer.analyze_frame(frame)
# Returns: {"faces_detected": int, "emotions": list, "frame_with_detections": array}
```

### DatabaseManager
```python
from src.database.db_manager import get_database_manager

db = get_database_manager()
db.save_emotion_record(source_type="live", emotion="Happy", confidence=0.95)
records = db.get_emotion_records(limit=100)
```

---

## 🐛 Troubleshooting

### Camera Not Detected
```bash
# List camera devices
python -c "import cv2; print(cv2.VideoCapture(0).isOpened())"

# Try different device index
CAMERA_DEVICE_INDEX=1
```

### Out of Memory
- Reduce image resolution
- Increase frame skip rate
- Use GPU acceleration

### Model Not Found
```bash
# Pre-trained model will be auto-created if missing
# Or download from: [model-url-here]
```

### Database Lock
```bash
# Reset database
rm data/emotion_detection.db
```

---

## 📝 Logging

View application logs:
```bash
# Real-time logs
tail -f logs/app.log

# Filter by level
grep "ERROR" logs/app.log
```

---

## 🤝 Contributing

Contributions welcome! Areas for enhancement:
- Additional emotion categories
- Alternative face detection models
- Performance optimizations
- UI/UX improvements
- Documentation

---

## 📄 License

MIT License - See LICENSE file for details

---

## 👨‍💼 Project Info

- **Version:** 1.0.0
- **Python:** 3.8+
- **Framework:** Streamlit 1.28+
- **ML Framework:** TensorFlow 2.13+
- **Last Updated:** 2026-03-11

---

## 🎯 Roadmap

- [ ] Cloud deployment templates (AWS, GCP, Azure)
- [ ] Mobile app support (TensorFlow Lite)
- [ ] Advanced emotion recognition (voice + facial)
- [ ] Multi-language support
- [ ] Real-time 3D emotion visualization
- [ ] Integration with CRM/Analytics platforms
- [ ] Fine-tuning with transfer learning
- [ ] Stress detection and wellness applications

---

## 📞 Support

For issues and questions:
- Check [troubleshooting section](#troubleshooting)
- Review logs in `logs/app.log`
- Check GitHub issues
- Create detailed bug reports with:
  - Python version
  - OS information
  - Error traceback
  - Steps to reproduce

---

**Made with ❤️ for facial emotion recognition**
