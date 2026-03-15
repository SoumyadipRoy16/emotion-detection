"""
Emotion Analysis Engine
Combines face detection and emotion prediction
"""

import numpy as np
import cv2
from collections import deque
from src.models.emotion_model import get_emotion_model
from src.processors.face_detector import get_face_detector
from src.config import SMOOTHING_WINDOW, EMOTION_CLASSES
from src.utils.logger import setup_logger
from datetime import datetime
import json

logger = setup_logger(__name__)


class EmotionAnalyzer:
    """Analyzes emotions in images/video frames"""
    
    def __init__(self, smoothing_window=SMOOTHING_WINDOW):
        """
        Initialize emotion analyzer
        
        Args:
            smoothing_window: Number of frames for emotion smoothing
        """
        self.face_detector = get_face_detector()
        self.emotion_model = get_emotion_model()
        self.smoothing_window = smoothing_window
        self.emotion_history = {}  # Store emotion history per face
        
    def analyze_frame(self, frame):
        """
        Analyze emotions in a single frame
        
        Args:
            frame: Input video frame
            
        Returns:
            dict: Analysis results including faces and emotions
        """
        try:
            # Detect faces
            faces = self.face_detector.detect_faces(frame)
            
            if not faces:
                return {
                    "timestamp": datetime.now().isoformat(),
                    "faces_detected": 0,
                    "emotions": [],
                    "frame_with_detections": frame
                }
            
            # Preprocess and predict emotions
            emotions = []
            for face in faces:
                try:
                    # Preprocess face
                    processed_face = self.face_detector.preprocess_face(face["face_image"])
                    
                    if processed_face is not None:
                        # Predict emotion
                        emotion_result = self.emotion_model.predict(processed_face)
                        emotion_result["bbox"] = face["bbox"]
                        emotion_result["face_confidence"] = float(face["confidence"])
                        emotions.append(emotion_result)
                        
                except Exception as e:
                    logger.warning(f"Failed to process face: {str(e)}")
                    continue
            
            # Draw detections
            frame_with_detections = self.face_detector.draw_face_boxes(
                frame, 
                faces, 
                emotions
            )
            
            return {
                "timestamp": datetime.now().isoformat(),
                "faces_detected": len(faces),
                "emotions": emotions,
                "frame_with_detections": frame_with_detections
            }
            
        except Exception as e:
            logger.error(f"Frame analysis failed: {str(e)}")
            return {
                "timestamp": datetime.now().isoformat(),
                "faces_detected": 0,
                "emotions": [],
                "frame_with_detections": frame,
                "error": str(e)
            }
    
    def analyze_video(self, video_path, sample_rate=1):
        """
        Analyze emotions in a video file
        
        Args:
            video_path: Path to video file
            sample_rate: Analyze every nth frame
            
        Returns:
            dict: Video analysis results
        """
        results = {
            "video_path": video_path,
            "frames_analyzed": 0,
            "total_frames": 0,
            "emotions_detected": [],
            "emotion_statistics": {},
            "errors": []
        }
        
        try:
            cap = cv2.VideoCapture(video_path)
            
            if not cap.isOpened():
                logger.error(f"Failed to open video: {video_path}")
                return results
            
            results["total_frames"] = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            frame_count = 0
            emotion_counter = {emotion: 0 for emotion in EMOTION_CLASSES}
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Analyze every nth frame
                if frame_count % sample_rate == 0:
                    analysis = self.analyze_frame(frame)
                    results["frames_analyzed"] += 1
                    
                    for emotion in analysis["emotions"]:
                        results["emotions_detected"].append({
                            "frame": frame_count,
                            "emotion": emotion["emotion"],
                            "confidence": emotion["confidence"]
                        })
                        emotion_counter[emotion["emotion"]] += 1
                
                frame_count += 1
            
            cap.release()
            
            # Calculate statistics
            total_emotions = sum(emotion_counter.values())
            if total_emotions > 0:
                results["emotion_statistics"] = {
                    emotion: (count / total_emotions) * 100
                    for emotion, count in emotion_counter.items()
                }
            
            logger.info(f"Video analysis complete: {results['frames_analyzed']} frames analyzed")
            
        except Exception as e:
            logger.error(f"Video analysis failed: {str(e)}")
            results["errors"].append(str(e))
        
        return results
    
    def analyze_image(self, image_path):
        """
        Analyze emotions in a static image
        
        Args:
            image_path: Path to image file
            
        Returns:
            dict: Image analysis results
        """
        try:
            image = cv2.imread(image_path)
            
            if image is None:
                logger.error(f"Failed to read image: {image_path}")
                return {"error": "Failed to read image"}
            
            return self.analyze_frame(image)
            
        except Exception as e:
            logger.error(f"Image analysis failed: {str(e)}")
            return {"error": str(e)}
    
    def get_emotion_statistics(self, analysis_results):
        """
        Calculate emotion statistics from analysis results
        
        Args:
            analysis_results: Results from analyze_frame or analyze_video
            
        Returns:
            dict: Emotion statistics
        """
        emotions = analysis_results.get("emotions", [])
        
        if not emotions:
            return {emotion: 0 for emotion in EMOTION_CLASSES}
        
        emotion_counts = {emotion: 0 for emotion in EMOTION_CLASSES}
        
        for emotion_result in emotions:
            emotion = emotion_result.get("emotion", "Unknown")
            if emotion in emotion_counts:
                emotion_counts[emotion] += 1
        
        total = sum(emotion_counts.values())
        
        return {
            emotion: (count / total * 100) if total > 0 else 0
            for emotion, count in emotion_counts.items()
        }


# Create global analyzer instance
def get_emotion_analyzer():
    """Get or create the emotion analyzer instance"""
    return EmotionAnalyzer()
