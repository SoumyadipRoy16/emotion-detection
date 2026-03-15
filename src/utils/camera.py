"""
Camera Handler for Live Video Capture
Manages real-time camera access and frame processing
"""

import cv2
import streamlit as st
import numpy as np
from src.config import CAMERA_SETTINGS
from src.utils.logger import setup_logger
import threading
from collections import deque
import time

logger = setup_logger(__name__)


class CameraHandler:
    """Handles real-time camera capture and processing"""
    
    def __init__(self, camera_settings=None):
        """
        Initialize camera handler
        
        Args:
            camera_settings: Dictionary with camera configuration
        """
        self.camera_settings = camera_settings or CAMERA_SETTINGS
        self.cap = None
        self.frame_queue = deque(maxlen=5)
        self.is_running = False
        self.current_frame = None
        self.lock = threading.Lock()
        
    def initialize_camera(self, device_index=0):
        """
        Initialize camera capture
        
        Args:
            device_index: Camera device index
            
        Returns:
            bool: True if successful
        """
        try:
            self.cap = cv2.VideoCapture(device_index)
            
            if not self.cap.isOpened():
                logger.error(f"Failed to open camera device {device_index}")
                return False
            
            # Set camera properties
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.camera_settings["resolution"][0])
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.camera_settings["resolution"][1])
            self.cap.set(cv2.CAP_PROP_FPS, self.camera_settings["fps"])
            
            logger.info("Camera initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Camera initialization failed: {str(e)}")
            return False
    
    def get_frame(self):
        """
        Capture a single frame from camera
        
        Returns:
            tuple: (success: bool, frame: numpy.ndarray)
        """
        try:
            if self.cap is None:
                self.initialize_camera()
            
            ret, frame = self.cap.read()
            
            if ret:
                # Apply transformations
                if self.camera_settings.get("flip_horizontal", False):
                    frame = cv2.flip(frame, 1)
                if self.camera_settings.get("flip_vertical", False):
                    frame = cv2.flip(frame, 0)
                
                return True, frame
            else:
                logger.warning("Failed to capture frame")
                return False, None
                
        except Exception as e:
            logger.error(f"Frame capture failed: {str(e)}")
            return False, None
    
    def get_frame_continuously(self):
        """
        Generator to continuously yield frames
        
        Yields:
            tuple: (success: bool, frame: numpy.ndarray)
        """
        while True:
            ret, frame = self.get_frame()
            yield ret, frame
            time.sleep(1 / self.camera_settings["fps"])
    
    def release(self):
        """Release camera resources"""
        try:
            if self.cap is not None:
                self.cap.release()
                logger.info("Camera released successfully")
        except Exception as e:
            logger.error(f"Failed to release camera: {str(e)}")
    
    def get_camera_info(self):
        """Get camera information"""
        try:
            if self.cap is None:
                return None
            
            return {
                "resolution": (
                    int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
                    int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                ),
                "fps": int(self.cap.get(cv2.CAP_PROP_FPS)),
                "brightness": int(self.cap.get(cv2.CAP_PROP_BRIGHTNESS)),
                "contrast": int(self.cap.get(cv2.CAP_PROP_CONTRAST))
            }
        except Exception as e:
            logger.error(f"Failed to get camera info: {str(e)}")
            return None


# Global camera instance
_camera_instance = None


def get_camera_handler():
    """Get or create camera handler instance"""
    global _camera_instance
    
    if _camera_instance is None:
        _camera_instance = CameraHandler()
        _camera_instance.initialize_camera()
    
    return _camera_instance


def release_camera():
    """Release camera resources"""
    global _camera_instance
    if _camera_instance is not None:
        _camera_instance.release()
        _camera_instance = None
