"""
Canvas and Visualization Utilities
"""

import cv2
import numpy as np
from src.config import EMOTION_COLORS, EMOTION_EMOJIS
from PIL import Image, ImageDraw, ImageFont
import streamlit as st


class CanvasUtil:
    """Utilities for canvas drawing and visualization"""
    
    @staticmethod
    def draw_emotion_label(image, emotion, confidence, position, font_scale=1.2):
        """
        Draw emotion label on image
        
        Args:
            image: Input image
            emotion: Emotion text
            confidence: Confidence score
            position: (x, y) position
            font_scale: Font size
            
        Returns:
            Modified image
        """
        x, y = position
        color = tuple(int(EMOTION_COLORS[emotion].lstrip('#')[i:i+2], 16) 
                     for i in (4, 2, 0))  # BGR format
        
        text = f"{emotion} ({confidence:.2f})"
        
        cv2.putText(
            image,
            text,
            (x, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            font_scale,
            color,
            2
        )
        
        return image
    
    @staticmethod
    def draw_emotion_bar(image, emotion, confidence, position, bar_width=200, bar_height=20):
        """
        Draw emotion confidence bar
        
        Args:
            image: Input image
            emotion: Emotion text
            confidence: Confidence score
            position: (x, y) position
            bar_width: Width of confidence bar
            bar_height: Height of confidence bar
            
        Returns:
            Modified image
        """
        x, y = position
        
        # Draw background
        cv2.rectangle(image, (x, y), (x + bar_width, y + bar_height), (200, 200, 200), -1)
        
        # Draw filled bar
        bar_length = int(bar_width * confidence)
        color = tuple(int(EMOTION_COLORS[emotion].lstrip('#')[i:i+2], 16) 
                     for i in (4, 2, 0))
        cv2.rectangle(image, (x, y), (x + bar_length, y + bar_height), color, -1)
        
        return image
    
    @staticmethod
    def add_emoji_to_frame(image, emotion, position):
        """
        Add emoji to frame using PIL
        
        Args:
            image: Input image (BGR)
            emotion: Emotion text
            position: (x, y) position
            
        Returns:
            Modified image
        """
        try:
            # Convert to PIL
            image_pil = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
            
            # Get emoji
            emoji = EMOTION_EMOJIS.get(emotion, "😐")
            
            # Add text
            draw = ImageDraw.Draw(image_pil)
            draw.text(position, emoji, fill=(255, 255, 255))
            
            # Convert back to OpenCV
            return cv2.cvtColor(np.array(image_pil), cv2.COLOR_RGB2BGR)
            
        except Exception as e:
            return image
    
    @staticmethod
    def create_emotion_grid(emotions_dict, grid_height=300):
        """
        Create a visual grid of emotions with their percentages
        
        Args:
            emotions_dict: Dictionary with emotion -> percentage
            grid_height: Height of grid
            
        Returns:
            Image array
        """
        grid_width = 800
        num_emotions = len(emotions_dict)
        
        # Create blank image
        grid = np.ones((grid_height, grid_width, 3), dtype=np.uint8) * 255
        
        # Calculate bar height
        bar_height = grid_height // num_emotions
        
        y_offset = 0
        for emotion, percentage in emotions_dict.items():
            # Draw emotion label
            cv2.putText(
                grid,
                emotion,
                (10, y_offset + bar_height // 2 + 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 0, 0),
                1
            )
            
            # Draw percentage bar
            bar_width = int((grid_width - 150) * percentage / 100)
            color = tuple(int(EMOTION_COLORS[emotion].lstrip('#')[i:i+2], 16) 
                         for i in (4, 2, 0))
            
            cv2.rectangle(
                grid,
                (150, y_offset),
                (150 + bar_width, y_offset + bar_height - 2),
                color,
                -1
            )
            
            # Draw percentage text
            cv2.putText(
                grid,
                f"{percentage:.1f}%",
                (grid_width - 100, y_offset + bar_height // 2 + 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 0, 0),
                1
            )
            
            y_offset += bar_height
        
        return grid
    
    @staticmethod
    def create_dashboard_widget(emotion_stats, title="Emotion Distribution"):
        """
        Create a dashboard widget using Streamlit
        
        Args:
            emotion_stats: Dictionary with emotion statistics
            title: Widget title
        """
        st.subheader(title)
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Create bar chart
            import pandas as pd
            df = pd.DataFrame(list(emotion_stats.items()), 
                            columns=['Emotion', 'Percentage'])
            st.bar_chart(df.set_index('Emotion'))
        
        with col2:
            # Display stats
            for emotion, percentage in emotion_stats.items():
                emoji = EMOTION_EMOJIS.get(emotion, "")
                st.metric(f"{emoji} {emotion}", f"{percentage:.1f}%")


def visualize_emotion_timeline(emotions_list, window_size=30):
    """
    Create a timeline visualization of emotion changes
    
    Args:
        emotions_list: List of emotions detected over time
        window_size: Number of frames in window
        
    Returns:
        Image array
    """
    from collections import Counter
    
    if not emotions_list:
        return None
    
    height = 300
    width = min(len(emotions_list) * 10, 1200)
    
    timeline = np.ones((height, width, 3), dtype=np.uint8) * 255
    
    x_offset = 0
    for emotion in emotions_list[:width // 10]:
        color = tuple(int(EMOTION_COLORS[emotion].lstrip('#')[i:i+2], 16) 
                     for i in (4, 2, 0))
        cv2.rectangle(timeline, (x_offset, 0), (x_offset + 10, height), color, -1)
        x_offset += 10
    
    return timeline
