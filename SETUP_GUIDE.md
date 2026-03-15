# EMOTION DETECTION SYSTEM - COMPLETE SETUP GUIDE

## 📋 Terminal Commands - Complete Reference

This guide provides all terminal commands needed to set up, run, and deploy the Emotion Detection System from scratch.

---

## PART 1: INITIAL SETUP

### Step 1: Navigate to Project Directory
```bash
cd c:\Users\subho\Desktop\emotion-detection-system
```

### Step 2: Create Python Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Or for PowerShell
python -m venv venv
.\venv\Scripts\Activate.ps1

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Upgrade pip
```bash
python -m pip install --upgrade pip setuptools wheel
```

### Step 4: Install Dependencies
```bash
# Install all required packages
pip install -r requirements.txt

# Alternative: Install with specific version constraints
pip install --upgrade -r requirements.txt
```

### Step 5: Setup Environment Variables
```bash
# Copy template to actual .env file
copy .env.example .env

# Edit .env file with your settings (Windows)
notepad .env

# Or use editor of choice
```

### Step 6: Verify Installation
```bash
# Check Python version
python --version

# Check installed packages
pip list

# Check key packages
python -c "import streamlit; import cv2; import tensorflow as tf; print('All packages installed correctly!')"
```

---

## PART 2: RUNNING THE APPLICATION

### Method 1: Run Main Application (Recommended)
```bash
# Activate virtual environment first (if not already activated)
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Run Streamlit app
streamlit run app.py
```

**Output will show:**
```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.x.x:8501
```

### Method 2: Run Specific Pages
```bash
# Live detection
streamlit run pages/1_live_detection.py

# Image analysis
streamlit run pages/2_image_analysis.py

# Video analysis
streamlit run pages/3_video_analysis.py

# Analytics dashboard
streamlit run pages/4_analytics_dashboard.py
```

### Method 3: Custom Configuration
```bash
# Run with custom port
streamlit run app.py --server.port 8502

# Run in headless mode (no browser opening)
streamlit run app.py --server.headless true

# Run with logger debug info
streamlit run app.py --logger.level debug
```

---

## PART 3: DOWNLOAD AND SETUP PRE-TRAINED MODEL

The system can work with or without a pre-trained model. Here are options:

### Option A: Auto-Create Demo Model (Easiest)
```bash
# Just run the app - it will create a demo model automatically
streamlit run app.py
```

### Option B: Use Pre-trained Model (Better Accuracy)

Download the FER (Facial Expression Recognition) model:
```bash
# Create models directory if it doesn't exist
mkdir assets\models  # Windows
mkdir -p assets/models  # Linux/Mac

# Download pre-trained emotion model (example URLs)
# Save to: assets/models/emotion_model.h5

# Option 1: Using wget/curl
curl -o assets/models/emotion_model.h5 https://github.com/molitaka/emotions/raw/master/models/face_detection_model.h5

# Option 2: Using Python
python -c "
import urllib.request
url = 'https://github.com/molitaka/emotions/raw/master/models/face_detection_model.h5'
urllib.request.urlretrieve(url, 'assets/models/emotion_model.h5')
print('Model downloaded successfully!')
"
```

---

## PART 4: DATABASE SETUP

### SQLite (Default - No Setup Needed)
```bash
# Database will be auto-created at data/emotion_detection.db
# No additional commands needed

# View database
sqlite3 data/emotion_detection.db

# Check tables
.tables
```

### PostgreSQL (Optional - Production)
```bash
# Install PostgreSQL

# Windows: Download installer from postgresql.org
# Or use Chocolatey
choco install postgresql

# Linux/Mac: Use package manager
sudo apt-get install postgresql postgresql-contrib  # Ubuntu
brew install postgresql  # Mac

# Start PostgreSQL service
# Windows: Already installed as service
# Linux/Mac
sudo service postgresql start

# Create database and user
psql -U postgres
CREATE DATABASE emotion_detection;
CREATE USER emotion_user WITH PASSWORD 'password';
GRANT ALL PRIVILEGES ON DATABASE emotion_detection TO emotion_user;
\q

# Update .env file
# DB_TYPE=postgresql
# DATABASE_URL=postgresql://emotion_user:password@localhost:5432/emotion_detection
```

---

## PART 5: RUNNING WITH DOCKER (Optional)

### Prerequisites
```bash
# Install Docker Desktop from docker.com
# Verify installation
docker --version
docker run hello-world
```

### Build Docker Image
```bash
# Build from Dockerfile
docker build -t emotion-detection:latest .

# View built images
docker images
```

### Run Docker Container
```bash
# Run with Streamlit
docker run -p 8501:8501 emotion-detection:latest

# Run with persistent data
docker run -p 8501:8501 -v $(pwd)/data:/app/data emotion-detection:latest

# Run with camera access (Linux)
docker run -p 8501:8501 --device /dev/video0 emotion-detection:latest
```

### Using Docker Compose
```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f emotion-detection

# Restart services
docker-compose restart
```

---

## PART 6: ADVANCED SETUP

### Install GPU Support

#### NVIDIA GPU (CUDA)
```bash
# Download NVIDIA GPU drivers
# https://www.nvidia.com/Download/driverDetails.aspx

# Install CUDA Toolkit
# https://developer.nvidia.com/cuda-downloads

# Install cuDNN
# https://developer.nvidia.com/cudnn

# Verify CUDA
nvidia-smi

# Install TensorFlow GPU
pip uninstall tensorflow
pip install tensorflow[and-cuda]

# Test GPU
python -c "import tensorflow as tf; print(tf.config.list_physical_devices('GPU'))"
```

#### AMD GPU (ROCm)
```bash
# Install ROCm drivers
# https://rocmdocs.amd.com/

# Install TensorFlow ROCm
pip uninstall tensorflow
pip install tensorflow-rocm

# Verify
python -c "import tensorflow as tf; print(tf.sysconfig.get_build_info()['cuda_version'])"
```

### Development Setup
```bash
# Install development dependencies
pip install -r requirements.txt[dev]

# Or manually
pip install pytest pytest-cov black flake8

# Run tests
pytest tests/ -v

# Format code
black src/ pages/

# Check linting
flake8 src/ pages/
```

---

## PART 7: PRODUCTION DEPLOYMENT

### Option 1: Deploy with Streamlit Cloud
```bash
# Prerequisites: GitHub account with repo

# 1. Push code to GitHub
git init
git add .
git commit -m "Initial commit"
git push origin main

# 2. Go to streamlit.io/cloud
# 3. Click "New app" and select repository
# 4. Configure and deploy
```

### Option 2: Deploy with Heroku
```bash
# Install Heroku CLI
choco install heroku-cli  # Windows
brew install heroku/brew/heroku  # Mac

# Login to Heroku
heroku login

# Create app
heroku create emotion-detection

# Create Procfile
echo "web: streamlit run app.py --server.port \$PORT --server.address 0.0.0.0" > Procfile

# Deploy
git push heroku main

# View logs
heroku logs --tail
```

### Option 3: Deploy with AWS EC2
```bash
# SSH into EC2 instance
ssh -i key.pem ec2-user@ec2-instance-ip

# Install dependencies
sudo apt-get update
sudo apt-get install python3 python3-pip git

# Clone repository
git clone https://github.com/username/emotion-detection.git
cd emotion-detection

# Setup
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run with nohup
nohup streamlit run app.py --server.port 80 &

# Access at: http://ec2-instance-ip
```

### Option 4: Deploy with Nginx Reverse Proxy
```bash
# Install Nginx
sudo apt-get install nginx

# Create Nginx config
sudo nano /etc/nginx/sites-available/emotion-detection

# Add config:
server {
    listen 80;
    server_name yourdomain.com;
    
    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}

# Enable config
sudo ln -s /etc/nginx/sites-available/emotion-detection /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

# Run app in background
nohup streamlit run app.py &
```

---

## PART 8: MONITORING AND MAINTENANCE

### View Application Logs
```bash
# Real-time logs
tail -f logs/app.log

# Last 50 lines
tail -50 logs/app.log

# Search for errors
grep "ERROR" logs/app.log

# Count errors
grep -c "ERROR" logs/app.log
```

### Database Maintenance
```bash
# Clean old records (older than 30 days)
python -c "
from src.database.db_manager import get_database_manager
db = get_database_manager()
deleted = db.clear_old_records(days=30)
print(f'Deleted {deleted} old records')
"

# Backup database
cp data/emotion_detection.db data/emotion_detection.db.backup

# Restore from backup
cp data/emotion_detection.db.backup data/emotion_detection.db
```

### Performance Monitoring
```bash
# CPU and Memory usage
# Windows
tasklist /v | find "python"
Get-Process python | Select ProcessName, CPU, Memory

# Linux
ps aux | grep streamlit
top -p $(pgrep -f streamlit)

# Monitor GPU
nvidia-smi --query-gpu=memory.used,memory.free --format=csv,noheader
watch -n 1 nvidia-smi
```

---

## PART 9: TESTING

### Unit Tests
```bash
# Run all tests
pytest tests/ -v

# Run specific test
pytest tests/test_emotion_model.py -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run and show coverage report
coverage run -m pytest tests/
coverage report
coverage html
open htmlcov/index.html
```

### Manual Testing
```bash
# Test emotion model
python -c "
from src.models.emotion_model import get_emotion_model
model = get_emotion_model()
model.load_model()
print('Model loaded successfully!')
"

# Test face detector
python -c "
from src.processors.face_detector import get_face_detector
detector = get_face_detector()
detector.initialize()
print('Face detector initialized successfully!')
"

# Test camera
python -c "
from src.utils.camera import get_camera_handler
camera = get_camera_handler()
ret, frame = camera.get_frame()
print(f'Camera working: {ret}')
"
```

---

## PART 10: STOPPING AND CLEANUP

### Stop the Application
```bash
# Press Ctrl+C in terminal running Streamlit
# Or in another terminal:

# Windows
taskkill /IM streamlit.exe

# Linux/Mac
pkill -f streamlit
```

### Clean Up
```bash
# Deactivate virtual environment
deactivate

# Delete virtual environment if needed
rmdir /s venv  # Windows
rm -rf venv  # Linux/Mac

# Clear cache
rm -rf __pycache__
find . -type d -name __pycache__ -exec rm -rf {} +

# Clear Streamlit cache
rm -rf ~/.streamlit/cache
```

### Uninstall
```bash
# Remove all packages
pip freeze > requirements_backup.txt
pip uninstall -r requirements.txt -y

# Or uninstall specific packages
pip uninstall streamlit cv2 tensorflow
```

---

## 🚨 TROUBLESHOOTING COMMANDS

### Fix Common Issues
```bash
# Update pip and tools
python -m pip install --upgrade pip setuptools wheel

# Reinstall TensorFlow
pip uninstall tensorflow -y
pip install tensorflow --upgrade

# Check Python path
python -c "import sys; print(sys.executable)"

# Check installed packages
pip list | grep -E "streamlit|opencv|tensorflow|numpy"

# Verify imports work
python -c "
try:
    import streamlit
    import cv2
    import tensorflow
    import mediapipe
    print('All imports successful!')
except ImportError as e:
    print(f'Import error: {e}')
"

# Clear pip cache
pip cache purge

# Reinstall with no cache
pip install --no-cache-dir -r requirements.txt
```

### Port Already in Use
```bash
# Windows - Find process using port 8501
netstat -ano | findstr :8501
taskkill /PID <PID> /F

# Linux/Mac
lsof -i :8501
kill -9 <PID>

# Use different port
streamlit run app.py --server.port 8502
```

### Camera Issues
```bash
# List available cameras
python -c "
import cv2
for i in range(10):
    cap = cv2.VideoCapture(i)
    if cap.isOpened():
        print(f'Camera {i} is available')
        cap.release()
"

# Test camera feed
python -c "
import cv2
cap = cv2.VideoCapture(0)
if cap.isOpened():
    ret, frame = cap.read()
    print(f'Camera working: {ret}')
    cap.release()
else:
    print('Camera not available')
"
```

---

## 📊 PERFORMANCE OPTIMIZATION COMMANDS

```bash
# Monitor memory usage
python -c "
import psutil
process = psutil.Process()
print(f'Memory usage: {process.memory_info().rss / 1024 / 1024:.2f} MB')
"

# Profile application
python -m cProfile -s cumulative app.py

# Check TensorFlow GPU usage
python -c "
import tensorflow as tf
print('GPU available:', tf.test.is_built_with_cuda())
print('Devices:', tf.config.list_physical_devices())
"
```

---

## 🎓 NEXT STEPS

After successful setup:

1. **Explore Live Detection**: Test real-time emotion recognition
2. **Analyze Images**: Upload sample images to test accuracy
3. **Process Videos**: Analyze pre-recorded videos
4. **Review Analytics**: Check the analytics dashboard
5. **Customize Configuration**: Adjust settings in `src/config.py`
6. **Deploy Application**: Choose suitable deployment method
7. **Monitor Performance**: Keep eye on logs and performance

---

## 📞 QUICK REFERENCE

```bash
# One-liner quick start (Windows PowerShell)
python -m venv venv; .\venv\Scripts\Activate.ps1; pip install -r requirements.txt; streamlit run app.py

# One-liner quick start (Linux/Mac)
python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt && streamlit run app.py
```

---

**Ready to start? Run the quick start command above and open http://localhost:8501!**
