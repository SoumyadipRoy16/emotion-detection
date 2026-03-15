"""
Face Detection Engine
Uses MediaPipe for robust face detection
"""

import cv2
import numpy as np
import mediapipe as mp
import streamlit as st
from src.config import FACE_DETECTION_CONFIDENCE, IMAGE_SIZE
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class FaceDetector:
    """Detects faces in images using MediaPipe"""
    
    def __init__(self, min_confidence=FACE_DETECTION_CONFIDENCE):
        """
        Initialize face detector
        
        Args:
            min_confidence: Minimum confidence threshold
        """
        self.min_confidence = min_confidence
        self.use_mediapipe = hasattr(mp, "solutions") and hasattr(mp.solutions, "face_detection")
        self.mp_face_detection = mp.solutions.face_detection if self.use_mediapipe else None
        self.face_detection = None
        self.mp_drawing = mp.solutions.drawing_utils if self.use_mediapipe else None
        self.haar_detector = None
        
    @st.cache_resource
    def initialize(_self):
        """Initialize MediaPipe face detection (cached)"""
        try:
            if _self.use_mediapipe:
                _self.face_detection = _self.mp_face_detection.FaceDetection(
                    model_selection=1,
                    min_detection_confidence=_self.min_confidence
                )
                logger.info("Face detector initialized with MediaPipe")
            else:
                cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
                _self.haar_detector = cv2.CascadeClassifier(cascade_path)
                if _self.haar_detector.empty():
                    raise RuntimeError("Failed to load Haar cascade face detector")
                logger.warning("MediaPipe solutions API unavailable. Using OpenCV Haar fallback")
            return _self.face_detection
        except Exception as e:
            logger.error(f"Failed to initialize face detector: {str(e)}")
            raise
    
    def detect_faces(self, image):
        """
        Detect faces in image
        
        Args:
            image: Input image (BGR format from OpenCV)
            
        Returns:
            List of detected face locations and bounding boxes
        """
        try:
            if self.face_detection is None:
                self.initialize()
            
            # Convert BGR to RGB
            faces = []
            if self.use_mediapipe and self.face_detection is not None:
                image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                results = self.face_detection.process(image_rgb)
                detections = results.detections if results and results.detections else []
                h, w, c = image.shape
                
                for detection in detections:
                    bbox = detection.location_data.relative_bounding_box
                    
                    # Convert to pixel coordinates
                    x_min = int(bbox.xmin * w)
                    y_min = int(bbox.ymin * h)
                    width = int(bbox.width * w)
                    height = int(bbox.height * h)
                    
                    # Add padding
                    padding = 10
                    x_min = max(0, x_min - padding)
                    y_min = max(0, y_min - padding)
                    x_max = min(w, x_min + width + 2 * padding)
                    y_max = min(h, y_min + height + 2 * padding)
                    
                    face = {
                        "bbox": (x_min, y_min, x_max, y_max),
                        "confidence": detection.score[0],
                        "face_image": image[y_min:y_max, x_min:x_max].copy()
                    }
                    faces.append(face)
            else:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                detections = self.haar_detector.detectMultiScale(
                    gray,
                    scaleFactor=1.1,
                    minNeighbors=5,
                    minSize=(30, 30)
                ) if self.haar_detector is not None else []

                for (x, y, width, height) in detections:
                    x_min, y_min = max(0, x), max(0, y)
                    x_max = min(image.shape[1], x + width)
                    y_max = min(image.shape[0], y + height)
                    face = {
                        "bbox": (x_min, y_min, x_max, y_max),
                        "confidence": 0.8,
                        "face_image": image[y_min:y_max, x_min:x_max].copy()
                    }
                    faces.append(face)
            
            return faces
            
        except Exception as e:
            logger.error(f"Face detection failed: {str(e)}")
            return []
    
    def draw_face_boxes(self, image, faces, emotion_results=None):
        """
        Draw bounding boxes around detected faces
        
        Args:
            image: Input image
            faces: List of detected faces
            emotion_results: Optional emotion predictions
            
        Returns:
            Image with drawn boxes
        """
        output_image = image.copy()
        
        for idx, face in enumerate(faces):
            x_min, y_min, x_max, y_max = face["bbox"]
            
            # Determine color based on emotion
            color = (0, 255, 0)  # Default green
            if emotion_results and idx < len(emotion_results):
                emotion = emotion_results[idx].get("emotion", "Unknown")
                # Map emotion to color
                emotion_colors = {
                    "Angry": (0, 0, 255),      # Red
                    "Happy": (0, 255, 0),      # Green
                    "Sad": (255, 0, 0),        # Blue
                    "Surprised": (0, 255, 255),  # Yellow
                    "Neutral": (128, 128, 128),  # Gray
                    "Disgusted": (0, 165, 255),  # Orange
                    "Fearful": (150, 0, 255),    # Purple
                }
                color = emotion_colors.get(emotion, (0, 255, 0))
            
            # Draw rectangle
            cv2.rectangle(output_image, (x_min, y_min), (x_max, y_max), color, 2)
            
            # Draw emotion label if available
            if emotion_results and idx < len(emotion_results):
                emotion = emotion_results[idx].get("emotion", "Unknown")
                confidence = emotion_results[idx].get("confidence", 0)
                label = f"{emotion} ({confidence:.2f})"
                
                # Put text
                cv2.putText(
                    output_image,
                    label,
                    (x_min, y_min - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    color,
                    2
                )
        
        return output_image
    
    def extract_faces(self, image):
        """
        Extract face crops from image
        
        Args:
            image: Input image
            
        Returns:
            List of face crops, ready for emotion prediction
        """
        faces = self.detect_faces(image)
        return [face["face_image"] for face in faces]
    
    def preprocess_face(self, face_image):
        """
        Preprocess face image for emotion model
        
        Args:
            face_image: Face crop
            
        Returns:
            Preprocessed face image
        """
        try:
            # Convert to grayscale
            if len(face_image.shape) == 3:
                gray = cv2.cvtColor(face_image, cv2.COLOR_BGR2GRAY)
            else:
                gray = face_image
            
            # Resize to model input size
            resized = cv2.resize(gray, IMAGE_SIZE)
            
            # Histogram equalization for better contrast
            equalized = cv2.equalizeHist(resized)
            
            return equalized
            
        except Exception as e:
            logger.error(f"Face preprocessing failed: {str(e)}")
            return None


# Create global face detector instance
@st.cache_resource
def get_face_detector():
    """Get or create the face detector instance"""
    detector = FaceDetector()
    detector.initialize()
    return detector
