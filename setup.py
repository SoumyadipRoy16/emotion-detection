"""
Setup configuration for Emotion Detection System
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="emotion-detection-system",
    version="1.0.0",
    author="AI Development Team",
    author_email="dev@emotion-detection.com",
    description="Production-ready real-time facial emotion recognition system",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/emotion-detection-system",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "Topic :: Multimedia :: Graphics :: Viewers",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    python_requires=">=3.8",
    install_requires=[
        "streamlit>=1.28.0",
        "opencv-python>=4.8.0",
        "numpy>=1.24.0",
        "pandas>=2.0.0",
        "tensorflow>=2.13.0",
        "mediapipe>=0.10.0",
        "sqlalchemy>=2.0.0",
        "python-dotenv>=1.0.0",
        "plotly>=5.16.0",
        "Pillow>=10.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "black>=23.7.0",
            "flake8>=6.0.0",
        ],
        "gpu": [
            "tensorflow-gpu>=2.13.0",
            "cuda-python>=12.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "emotion-detection=app:main",
        ],
    },
)
