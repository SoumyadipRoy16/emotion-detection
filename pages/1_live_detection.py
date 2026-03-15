"""
Streamlit Page 1: Live Camera Emotion Detection
"""

import streamlit as st
import cv2
import numpy as np
from datetime import datetime
from collections import Counter
from src.processors.emotion_analyzer import get_emotion_analyzer
from src.utils.camera import get_camera_handler
from src.database.db_manager import get_database_manager
from src.config import EMOTION_EMOJIS, EMOTION_CLASSES
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

st.set_page_config(
    page_title="Live Emotion Detection",
    page_icon="🎥",
    layout="wide"
)

st.title("🎥 Live Camera Emotion Detection")
st.markdown("Real-time facial emotion recognition using your webcam")

# ============================================================================
# SIDEBAR SETTINGS
# ============================================================================
with st.sidebar:
    st.header("Settings")
    
    detection_confidence = st.slider(
        "Face Detection Confidence",
        0.0, 1.0, 0.5,
        help="Minimum confidence for face detection"
    )
    
    display_fps = st.checkbox("Show FPS", value=False)
    display_bbox = st.checkbox("Show Face Boxes", value=True)
    display_stats = st.checkbox("Show Live Stats", value=True)
    
    max_faces = st.slider("Max Faces to Detect", 1, 20, 5)
    
    sampling_rate = st.slider(
        "Frame Sampling Rate",
        1, 10, 2,
        help="Process every nth frame (higher = faster but less accurate)"
    )

# ============================================================================
# SESSION STATE
# ============================================================================
if "detection_running" not in st.session_state:
    st.session_state.detection_running = False
    st.session_state.emotion_history = []
    st.session_state.total_faces = 0
    st.session_state.frame_count = 0

# ============================================================================
# MAIN CONTENT
# ============================================================================
col_video, col_stats = st.columns([3, 1])

with col_video:
    frame_placeholder = st.empty()

with col_stats:
    st.subheader("📊 Real-time Stats")
    stats_placeholder = st.empty()

# ============================================================================
# CONTROL BUTTONS
# ============================================================================
col_btn1, col_btn2, col_btn3 = st.columns(3)

with col_btn1:
    if st.button("▶️ Start Detection", key="start_btn", use_container_width=True):
        st.session_state.detection_running = True
        st.rerun()

with col_btn2:
    if st.button("⏹️ Stop Detection", key="stop_btn", use_container_width=True):
        st.session_state.detection_running = False
        st.rerun()

with col_btn3:
    if st.button("🔄 Reset Stats", key="reset_btn", use_container_width=True):
        st.session_state.emotion_history = []
        st.session_state.total_faces = 0
        st.session_state.frame_count = 0
        st.success("Stats reset!")

# ============================================================================
# LIVE DETECTION LOOP
# ============================================================================
if st.session_state.detection_running:
    try:
        camera = get_camera_handler()
        analyzer = get_emotion_analyzer()
        db = get_database_manager()
        
        logger.info("Starting live detection...")
        progress = st.progress(0)
        
        max_iterations = 100
        
        for iteration in range(max_iterations):
            # Check if stop button was pressed
            if not st.session_state.detection_running:
                break
            
            # Capture and analyze frames
            for _ in range(sampling_rate):
                ret, frame = camera.get_frame()
                if not ret:
                    st.error("Failed to capture frame. Check your camera.")
                    break
            
            # Analyze frame
            analysis = analyzer.analyze_frame(frame)
            st.session_state.frame_count += 1
            
            # Update history
            for emotion in analysis["emotions"]:
                st.session_state.emotion_history.append(emotion["emotion"])
                
                # Save to database
                db.save_emotion_record(
                    source_type="live",
                    emotion=emotion["emotion"],
                    confidence=emotion["confidence"],
                    face_count=analysis["faces_detected"]
                )
            
            st.session_state.total_faces += analysis["faces_detected"]
            
            # Display frame
            display_frame = analysis["frame_with_detections"]
            frame_placeholder.image(
                cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB),
                use_column_width=True
            )
            
            # Update statistics
            if display_stats and st.session_state.emotion_history:
                with stats_placeholder.container():
                    emotion_counts = Counter(st.session_state.emotion_history)
                    total = sum(emotion_counts.values())
                    
                    st.metric("Total Detections", total)
                    st.metric("Avg Faces/Frame", 
                             round(st.session_state.total_faces / st.session_state.frame_count, 2))
                    
                    st.subheader("Emotions")
                    for emotion in EMOTION_CLASSES:
                        count = emotion_counts.get(emotion, 0)
                        pct = (count / total * 100) if total > 0 else 0
                        emoji = EMOTION_EMOJIS.get(emotion, "")
                        st.write(f"{emoji} {emotion}: {pct:.1f}%")
            
            progress.progress((iteration + 1) / max_iterations)
        
        st.success("✓ Detection completed!")
        
    except Exception as e:
        st.error(f"Error during detection: {str(e)}")
        logger.error(f"Live detection error: {str(e)}")
    
    finally:
        st.session_state.detection_running = False
