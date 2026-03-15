FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libglib2.0-0 \
    libgl1-mesa-glx \
    curl \
    git \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip
RUN pip install --upgrade pip setuptools wheel

# Copy requirements first (for Docker layer caching)
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p data logs assets/models assets/models/huggingface

# Pre-download HF model at build time (cached in image)
RUN python -c "from transformers import AutoImageProcessor, AutoModelForImageClassification; \
    AutoImageProcessor.from_pretrained('trpakov/vit-face-expression', cache_dir='assets/models/huggingface'); \
    AutoModelForImageClassification.from_pretrained('trpakov/vit-face-expression', cache_dir='assets/models/huggingface')"

# Expose Streamlit port
EXPOSE 8501

# Set environment variables
ENV STREAMLIT_SERVER_PORT=8501
ENV STREAMLIT_SERVER_ADDRESS=0.0.0.0
ENV STREAMLIT_SERVER_HEADLESS=true
ENV HF_CACHE_DIR=assets/models/huggingface

# Health check
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# Non-root user for security
RUN useradd -m appuser && chown -R appuser /app
USER appuser

# Run Streamlit app
CMD ["streamlit", "run", "app.py", "--server.fileWatcherType=none"]
