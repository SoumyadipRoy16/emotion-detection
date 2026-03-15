# EMOTION DETECTION SYSTEM - ONE-LINER COMMANDS
# Copy and paste these commands directly into terminal

## ============================================================================
## WINDOWS (PowerShell or Command Prompt)
## ============================================================================

# [OPTION 1] - Fastest Way (Windows PowerShell)
# Copy this entire line and paste into PowerShell:
cd c:\Users\subho\Desktop\emotion-detection-system; python -m venv venv; .\venv\Scripts\Activate.ps1; pip install -r requirements.txt; streamlit run app.py

# [OPTION 2] - Windows Command Prompt (cmd.exe)
cd /d c:\Users\subho\Desktop\emotion-detection-system && python -m venv venv && venv\Scripts\activate.bat && pip install -r requirements.txt && streamlit run app.py

# [OPTION 3] - Using batch file (simplest)
# Just double-click: quickstart.bat


## ============================================================================
## LINUX / macOS
## ============================================================================

# [OPTION 1] - Single line (bash)
cd ~/Desktop/emotion-detection-system && python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt && streamlit run app.py

# [OPTION 2] - Using shell script (simplest)
chmod +x ~/Desktop/emotion-detection-system/quickstart.sh && ~/Desktop/emotion-detection-system/quickstart.sh


## ============================================================================
## STEP-BY-STEP COMMANDS (If one-liners don't work)
## ============================================================================

# STEP 1: Navigate to project
cd c:\Users\subho\Desktop\emotion-detection-system  # Windows
cd ~/Desktop/emotion-detection-system  # macOS/Linux

# STEP 2: Create virtual environment
python -m venv venv  # Python 3.9+
# or
python3 -m venv venv  # Python 3.8

# STEP 3: Activate virtual environment
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# Windows (Command Prompt):
venv\Scripts\activate.bat
# Linux/macOS:
source venv/bin/activate

# STEP 4: Upgrade pip
python -m pip install --upgrade pip

# STEP 5: Install dependencies
pip install -r requirements.txt

# STEP 6: Run the application
streamlit run app.py


## ============================================================================
## VERIFY INSTALLATION (copy each line separately)
## ============================================================================

# Check Python version
python --version

# Check if virtual environment is active
pip --version

# Verify key packages installed
python -c "import streamlit; import cv2; import tensorflow as tf; print('✓ All packages installed!')"

# Test camera
python -c "import cv2; cap = cv2.VideoCapture(0); print('✓ Camera available!' if cap.isOpened() else '✗ Camera not available')"

# Test emotion model loading
python -c "from src.models.emotion_model import get_emotion_model; model = get_emotion_model(); print('✓ Model initialized!')"


## ============================================================================
## RUNNING SPECIFIC PAGES (after app is running)
## ============================================================================

# Stop current app (Ctrl+C in the terminal)

# Then run specific page:
streamlit run pages/1_live_detection.py
streamlit run pages/2_image_analysis.py
streamlit run pages/3_video_analysis.py
streamlit run pages/4_analytics_dashboard.py


## ============================================================================
## DOCKER SETUP (if you prefer containerization)
## ============================================================================

# Build image
docker build -t emotion-detection .

# Run container
docker run -p 8501:8501 emotion-detection

# Stop container
# Press Ctrl+C

# Using Docker Compose:
docker-compose up
docker-compose down


## ============================================================================
## TROUBLESHOOTING COMMANDS
## ============================================================================

# If "module not found" error:
pip install --upgrade -r requirements.txt

# If port 8501 is already in use:
streamlit run app.py --server.port 8502

# Clear Streamlit cache:
rm -rf ~/.streamlit/cache  # Linux/macOS
rmdir %USERPROFILE%\.streamlit\cache  # Windows

# Reset database (delete all records):
rm data/emotion_detection.db

# Check GPU availability:
python -c "import tensorflow as tf; print(tf.config.list_physical_devices('GPU'))"

# Find process using port 8501:
# Windows:
netstat -ano | findstr :8501
# Linux/macOS:
lsof -i :8501


## ============================================================================
## USEFUL COMMANDS FOR DEVELOPMENT
## ============================================================================

# Deactivate virtual environment:
deactivate

# Install additional package:
pip install <package-name>

# View help for Streamlit commands:
streamlit --help

# Run app with debug logging:
streamlit run app.py --logger.level=debug

# Format code with Black:
black src/ pages/

# Run tests:
pytest tests/ -v

# Generate test coverage report:
pytest tests/ --cov=src --cov-report=html

# List all Python packages:
pip list

# Export requirements to new file:
pip freeze > requirements-exact.txt


## ============================================================================
## ACCESSING THE APPLICATION
## ============================================================================

# After running "streamlit run app.py", you will see:
# 
#   You can now view your Streamlit app in your browser.
#   Local URL: http://localhost:8501
#   Network URL: http://192.168.x.x:8501
#
# Open any of these URLs in your web browser to use the application


## ============================================================================
## DEPLOYMENT COMMANDS
## ============================================================================

# Deploy to Streamlit Cloud:
# (requires GitHub account)
# 1. Push code to GitHub
git init
git add .
git commit -m "Initial commit"
# 2. Go to streamlit.io/cloud and deploy

# Deploy with Heroku:
heroku create emotion-detection
git push heroku main

# Check app logs:
streamlit logs

# Monitor performance:
htop  # Linux/macOS (Ctrl+C to exit)
Get-Process python | Select ProcessName, CPU, Memory  # Windows PowerShell


## ============================================================================
## ADVANCED: SETUP WITH GPU SUPPORT
## ============================================================================

# For NVIDIA GPU:
pip uninstall tensorflow -y
pip install tensorflow[and-cuda]

# For AMD GPU:
pip uninstall tensorflow -y
pip install tensorflow-rocm

# Verify GPU works:
python -c "import tensorflow as tf; print('GPUs:', len(tf.config.list_physical_devices('GPU'))); print('GPU device:', tf.test.is_built_with_cuda())"


## ============================================================================
## QUICK REFERENCE - MOST IMPORTANT COMMANDS
## ============================================================================

# 1. First time setup (choose ONE option):
# Option A - Windows PowerShell (easiest):
cd c:\Users\subho\Desktop\emotion-detection-system; python -m venv venv; .\venv\Scripts\Activate.ps1; pip install -r requirements.txt; streamlit run app.py

# Option B - Linux/macOS (easiest):
cd ~/Desktop/emotion-detection-system && python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt && streamlit run app.py

# 2. Subsequent times (just activate and run):
# Windows:
cd c:\Users\subho\Desktop\emotion-detection-system && venv\Scripts\activate.bat && streamlit run app.py
# Linux/macOS:
cd ~/Desktop/emotion-detection-system && source venv/bin/activate && streamlit run app.py

# 3. Stop the application:
# Ctrl+C (in the terminal where Streamlit is running)

# 4. Install new package:
pip install <package-name>

# 5. View application logs:
tail -f logs/app.log  # Linux/macOS
Get-Content logs/app.log -Wait  # Windows PowerShell


## ============================================================================
## EXPECTED OUTPUT STRUCTURE AFTER SETUP
## ============================================================================

emotion-detection-system/
├── venv/                    # Virtual environment (created)
├── data/                    # Database and cache (created)
├── logs/                    # Application logs (created)
├── src/                     # Source code ✓
├── pages/                   # Streamlit pages ✓
├── app.py                   # Main app ✓
├── requirements.txt         # Dependencies ✓
├── .streamlit/
│   └── config.toml         # Streamlit config ✓
├── .env                     # Environment vars (created)
├── README.md               # Documentation ✓
└── ...

# When running, you should see:
# ✓ All imports successful
# ✓ Configuration loaded
# ✓ Face detector initialized
# ✓ Model loaded
# ✓ Database initialized
# ✓ Streamlit running at http://localhost:8501


## ============================================================================
## FINAL CHECKLIST
## ============================================================================

☐ Project directory exists
☐ Virtual environment created and activated
☐ All dependencies installed
☐ .env file created
☐ data/ directory created
☐ logs/ directory created
☐ Streamlit app starts without errors
☐ Can open http://localhost:8501 in browser
☐ Live detection page works
☐ Image analysis works
☐ Video analysis works
☐ Analytics dashboard shows data

If all checked, you're ready to use the Emotion Detection System!
