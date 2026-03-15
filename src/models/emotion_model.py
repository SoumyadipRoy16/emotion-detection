"""
Emotion Detection Model Handler
Manages model loading, caching, and prediction
"""

import numpy as np
import cv2
from PIL import Image
import streamlit as st
import torch
from transformers import AutoImageProcessor, AutoModelForImageClassification
from src.config import (
    HF_EMOTION_MODEL_ID,
    HF_CACHE_DIR,
    EMOTION_CLASSES, 
    IMAGE_SIZE,
    CONFIDENCE_THRESHOLD
)
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class EmotionModel:
    """Handles emotion detection model operations"""
    
    def __init__(self, model_path=None):
        """
        Initialize the emotion model
        
        Args:
            model_path: Path to the pre-trained model
        """
        self.model_path = model_path
        self.model = None
        self.processor = None
        self.hf_model_id = HF_EMOTION_MODEL_ID
        self.hf_cache_dir = HF_CACHE_DIR
        self.emotion_classes = EMOTION_CLASSES
        self.image_size = IMAGE_SIZE
        self.confidence_threshold = CONFIDENCE_THRESHOLD
        self.label_mapping = {
            "angry": "Angry",
            "anger": "Angry",
            "disgust": "Disgusted",
            "disgusted": "Disgusted",
            "fear": "Fearful",
            "fearful": "Fearful",
            "happy": "Happy",
            "happiness": "Happy",
            "joy": "Happy",
            "neutral": "Neutral",
            "sad": "Sad",
            "sadness": "Sad",
            "surprise": "Surprised",
            "surprised": "Surprised",
        }
        
    @st.cache_resource
    def load_model(_self):
        """Load the Hugging Face pre-trained emotion model (cached)"""
        try:
            _self.processor = AutoImageProcessor.from_pretrained(
                _self.hf_model_id,
                cache_dir=_self.hf_cache_dir
            )
            _self.model = AutoModelForImageClassification.from_pretrained(
                _self.hf_model_id,
                cache_dir=_self.hf_cache_dir
            )
            _self.model.eval()
            logger.info(f"Hugging Face model loaded successfully: {_self.hf_model_id}")
            return _self.model
            
        except Exception as e:
            logger.error(f"Failed to load model: {str(e)}")
            raise
    
    def predict(self, face_image):
        """
        Predict emotion from a face image
        
        Args:
            face_image: Image array (48, 48, 1) or similar
            
        Returns:
            dict: Dictionary with emotion predictions and confidence
        """
        try:
            if self.model is None:
                self.load_model()
            
            # Preprocess image
            processed_image = self._preprocess_image(face_image)
            
            # Predict
            inputs = self.processor(images=processed_image, return_tensors="pt")
            with torch.no_grad():
                logits = self.model(**inputs).logits

            probabilities = torch.softmax(logits, dim=-1)[0].cpu().numpy()
            labels = [self.model.config.id2label[idx] for idx in range(len(probabilities))]

            emotion_scores = {emotion: 0.0 for emotion in self.emotion_classes}
            for label, score in zip(labels, probabilities):
                mapped_emotion = self._normalize_label(label)
                score = float(score)
                if mapped_emotion in emotion_scores:
                    emotion_scores[mapped_emotion] += score

            if all(score <= 0 for score in emotion_scores.values()):
                raise ValueError("Model returned labels that could not be mapped to supported emotions")

            predicted_emotion = max(emotion_scores, key=emotion_scores.get)
            confidence = float(emotion_scores[predicted_emotion])
            confidence_sum = sum(emotion_scores.values())
            if confidence_sum > 0:
                normalized_scores = {
                    emotion: float(score / confidence_sum)
                    for emotion, score in emotion_scores.items()
                }
                confidence = normalized_scores[predicted_emotion]
            else:
                normalized_scores = emotion_scores
            
            # Create result dictionary
            result = {
                "emotion": predicted_emotion,
                "confidence": float(confidence),
                "all_predictions": normalized_scores
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Prediction failed: {str(e)}")
            raise
    
    def _preprocess_image(self, image):
        """
        Preprocess image for model input
        
        Args:
            image: Input image array
            
        Returns:
            PIL image ready for Hugging Face model
        """
        if image is None:
            raise ValueError("Input image is None")

        if not isinstance(image, np.ndarray):
            image = np.array(image)

        if image.size == 0:
            raise ValueError("Input image is empty")

        if len(image.shape) == 2:
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        elif len(image.shape) == 3 and image.shape[2] == 3:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        elif len(image.shape) == 3 and image.shape[2] == 1:
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        else:
            raise ValueError(f"Unsupported image shape: {image.shape}")

        if self.image_size and image.shape[:2] != (self.image_size[1], self.image_size[0]):
            image = cv2.resize(image, self.image_size)

        return Image.fromarray(image.astype(np.uint8))

    def _normalize_label(self, label):
        """
        Normalize Hugging Face model labels to app emotion labels

        Args:
            label: Raw label from model output

        Returns:
            Normalized emotion class name
        """
        cleaned = str(label).strip().lower().replace("-", " ").replace("_", " ")

        if cleaned in self.label_mapping:
            return self.label_mapping[cleaned]

        for key, mapped in self.label_mapping.items():
            if key in cleaned:
                return mapped

        return "Neutral"
    
    def batch_predict(self, face_images):
        """
        Predict emotions for multiple face images
        
        Args:
            face_images: List of image arrays
            
        Returns:
            List of prediction dictionaries
        """
        predictions = []
        for face_image in face_images:
            try:
                pred = self.predict(face_image)
                predictions.append(pred)
            except Exception as e:
                logger.warning(f"Failed to predict for one image: {str(e)}")
                predictions.append({"emotion": "Unknown", "confidence": 0.0})
        
        return predictions
    
    def get_emotion_classes(self):
        """Get list of emotion classes"""
        return self.emotion_classes


# Create global model instance
@st.cache_resource
def get_emotion_model():
    """Get or create the emotion model instance"""
    return EmotionModel()
