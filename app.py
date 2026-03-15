"""
Main Streamlit Application - Emotion Detection System
Live camera-based emotion detection with multi-face support
"""

import streamlit as st
import cv2
import numpy as np
from datetime import datetime
import uuid
from src.config import (
    STREAMLIT_CONFIG, 
    EMOTION_CLASSES, 
    EMOTION_EMOJIS,
    ENABLE_ANALYTICS
)
from src.models.emotion_model import get_emotion_model
from src.processors.emotion_analyzer import get_emotion_analyzer
from src.processors.face_detector import get_face_detector
from src.utils.camera import get_camera_handler
from src.utils.canvas import CanvasUtil
from src.database.db_manager import get_database_manager
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================
st.set_page_config(
    page_title=STREAMLIT_CONFIG["page_title"],
    page_icon=STREAMLIT_CONFIG["page_icon"],
    layout=STREAMLIT_CONFIG["layout"],
    initial_sidebar_state=STREAMLIT_CONFIG["initial_sidebar_state"]
)

# ============================================================================
# CUSTOM STYLING
# ============================================================================
st.markdown("""
    <style>
    .stMetric {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 10px;
        margin: 5px 0;
    }
    
    .emotion-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    
    .detection-box {
        border: 2px solid #667eea;
        padding: 15px;
        border-radius: 10px;
        margin: 10px 0;
    }
    
    .title-bar {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 20px;
    }
    </style>
""", unsafe_allow_html=True)

# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
    st.session_state.emotion_history = []
    st.session_state.frame_count = 0
    st.session_state.start_time = datetime.now()
    st.session_state.detection_enabled = True

# ============================================================================
# HEADER
# ============================================================================
st.markdown("<div class='title-bar'><h1>😊 Emotion Detection System</h1><p>Real-time Facial Emotion Recognition</p></div>", 
            unsafe_allow_html=True)

# ============================================================================
# SIDEBAR CONFIGURATION
# ============================================================================
with st.sidebar:
    st.header("⚙️ Configuration")
    
    # Mode selection
    mode = st.radio(
        "Select Mode",
        ["🎥 Live Detection", "🖼️ Image Analysis", "🎬 Video Analysis", "📊 Analytics"],
        help="Choose the emotion detection mode"
    )
    
    # Detection settings
    st.subheader("Detection Settings")
    confidence_threshold = st.slider(
        "Confidence Threshold",
        0.0, 1.0, 0.5,
        help="Minimum confidence for emotion prediction"
    )
    
    enable_database = st.checkbox("Save to Database", value=True)
    show_statistics = st.checkbox("Show Real-time Stats", value=True)
    
    # About section
    st.divider()
    st.subheader("About")
    st.info("""
    **Emotion Detection System**
    - Real-time facial emotion recognition
    - Support for 7 emotions
    - Multi-face detection
    - Production-ready Streamlit app
    """)

# ============================================================================
# LIVE DETECTION MODE
# ============================================================================
if mode == "🎥 Live Detection":
    st.subheader("Live Camera Feed")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Camera feed placeholder
        frame_placeholder = st.empty()
        status_text = st.empty()
    
    with col2:
        st.subheader("📊 Emotion Stats")
        emotion_stats_placeholder = st.empty()
        metrics_col = st.columns(2)
    
    # Start/Stop buttons
    col_btn1, col_btn2, col_btn3 = st.columns(3)
    
    with col_btn1:
        start_detection = st.button("🎬 Start Detection", key="start_live")
    
    with col_btn2:
        stop_detection = st.button("⏹️ Stop Detection", key="stop_live")
    
    with col_btn3:
        reset_stats = st.button("🔄 Reset Stats", key="reset_live")
    
    if reset_stats:
        st.session_state.emotion_history = []
        st.session_state.frame_count = 0
        st.success("✓ Statistics reset")
    
    if start_detection:
        st.session_state.detection_enabled = True
        
        try:
            # Initialize modules
            camera = get_camera_handler()
            analyzer = get_emotion_analyzer()
            db = get_database_manager() if enable_database else None
            
            logger.info("Starting live emotion detection...")
            
            progress_bar = st.progress(0)
            
            # Live detection loop
            frame_count = 0
            max_frames = 50  # Limit frames for demo
            
            for frame_idx in range(max_frames):
                if not st.session_state.detection_enabled:
                    break
                
                # Capture frame
                ret, frame = camera.get_frame()
                
                if not ret:
                    status_text.error("❌ Failed to capture frame")
                    break
                
                # Analyze frame
                analysis = analyzer.analyze_frame(frame)
                
                st.session_state.emotion_history.extend([
                    e["emotion"] for e in analysis["emotions"]
                ])
                st.session_state.frame_count += 1
                
                # Save to database
                if db and analysis["emotions"]:
                    for emotion_result in analysis["emotions"]:
                        db.save_emotion_record(
                            source_type="live",
                            emotion=emotion_result["emotion"],
                            confidence=emotion_result["confidence"],
                            face_count=analysis["faces_detected"]
                        )
                
                # Display frame
                frame_placeholder.image(
                    cv2.cvtColor(analysis["frame_with_detections"], cv2.COLOR_BGR2RGB),
                    use_column_width=True
                )
                
                # Update statistics
                frame_count += 1
                progress_bar.progress((frame_idx + 1) / max_frames)
                
                if show_statistics and st.session_state.emotion_history:
                    from collections import Counter
                    emotion_counts = Counter(st.session_state.emotion_history)
                    total = sum(emotion_counts.values())
                    stats = {e: (c / total * 100) for e, c in emotion_counts.items()}
                    
                    with emotion_stats_placeholder.container():
                        for emotion in EMOTION_CLASSES:
                            pct = stats.get(emotion, 0)
                            emoji = EMOTION_EMOJIS.get(emotion, "")
                            st.metric(f"{emoji} {emotion}", f"{pct:.1f}%")
                
                status_text.info(f"🎯 Faces detected: {analysis['faces_detected']} | "
                               f"Frames analyzed: {st.session_state.frame_count}")
            
            st.success(f"✓ Detection complete! Analyzed {frame_count} frames")
            
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
            logger.error(f"Live detection error: {str(e)}")
        
        finally:
            st.session_state.detection_enabled = False

# ============================================================================
# IMAGE ANALYSIS MODE
# ============================================================================
elif mode == "🖼️ Image Analysis":
    st.subheader("Image-based Emotion Detection")
    
    uploaded_file = st.file_uploader("Upload an image", type=["jpg", "jpeg", "png", "bmp"])
    
    if uploaded_file is not None:
        try:
            # Load image
            image = cv2.imdecode(
                np.frombuffer(uploaded_file.read(), np.uint8),
                cv2.IMREAD_COLOR
            )
            
            # Analyze
            analyzer = get_emotion_analyzer()
            analysis = analyzer.analyze_frame(image)
            
            # Display results
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.image(
                    cv2.cvtColor(analysis["frame_with_detections"], cv2.COLOR_BGR2RGB),
                    use_column_width=True
                )
            
            with col2:
                st.subheader("Results")
                st.metric("Faces Detected", analysis["faces_detected"])
                
                for idx, emotion in enumerate(analysis["emotions"]):
                    st.write(f"**Face {idx + 1}:**")
                    st.metric(
                        f"{EMOTION_EMOJIS.get(emotion['emotion'])} {emotion['emotion']}",
                        f"{emotion['confidence']:.2%}"
                    )
            
            # Save to database
            if enable_database:
                db = get_database_manager()
                for emotion in analysis["emotions"]:
                    db.save_emotion_record(
                        source_type="image",
                        emotion=emotion["emotion"],
                        confidence=emotion["confidence"],
                        face_count=analysis["faces_detected"],
                        source_path=uploaded_file.name
                    )
                st.success("✓ Results saved to database")
            
        except Exception as e:
            st.error(f"❌ Error analyzing image: {str(e)}")
            logger.error(f"Image analysis error: {str(e)}")

# ============================================================================
# VIDEO ANALYSIS MODE
# ============================================================================
elif mode == "🎬 Video Analysis":
    st.subheader("Video-based Emotion Detection")
    
    uploaded_video = st.file_uploader("Upload a video", type=["mp4", "avi", "mov", "mkv"])
    
    if uploaded_video is not None:
        try:
            # Save to temporary file
            import tempfile
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp_file:
                tmp_file.write(uploaded_video.read())
                video_path = tmp_file.name
            
            # Analyze video
            analyzer = get_emotion_analyzer()
            st.info("Analyzing video... This may take a moment.")
            progress_bar = st.progress(0)
            
            results = analyzer.analyze_video(video_path, sample_rate=5)
            progress_bar.progress(100)
            
            # Display results
            st.subheader("Video Analysis Results")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Frames", results["total_frames"])
            with col2:
                st.metric("Frames Analyzed", results["frames_analyzed"])
            with col3:
                st.metric("Emotions Detected", len(results["emotions_detected"]))
            
            # Display emotion statistics
            st.subheader("Emotion Distribution")
            emotion_stats = analyzer.get_emotion_statistics(results)
            
            import pandas as pd
            stats_df = pd.DataFrame(
                list(emotion_stats.items()),
                columns=['Emotion', 'Percentage']
            ).sort_values('Percentage', ascending=False)
            
            st.bar_chart(stats_df.set_index('Emotion'))
            
        except Exception as e:
            st.error(f"❌ Error analyzing video: {str(e)}")
            logger.error(f"Video analysis error: {str(e)}")

# ============================================================================
# ANALYTICS DASHBOARD
# ============================================================================
elif mode == "📊 Analytics":
    st.subheader("Analytics Dashboard")
    
    try:
        db = get_database_manager()
        
        # Get statistics
        overall_stats = db.get_statistics_by_emotion()
        records = db.get_emotion_records(limit=100)
        
        # Display overall statistics
        st.subheader("Overall Emotion Statistics")
        
        if overall_stats:
            import pandas as pd
            stats_df = pd.DataFrame(
                list(overall_stats.items()),
                columns=['Emotion', 'Percentage']
            ).sort_values('Percentage', ascending=False)
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.bar_chart(stats_df.set_index('Emotion'))
            
            with col2:
                st.subheader("Top Emotions")
                for emotion, pct in stats_df.head(3).values:
                    emoji = EMOTION_EMOJIS.get(emotion, "")
                    st.metric(f"{emoji} {emotion}", f"{pct:.1f}%")
        else:
            st.info("No data available yet. Start detecting emotions to see analytics.")
        
        # Display recent records
        if records:
            st.subheader("Recent Detection Records")
            
            records_data = [{
                "Timestamp": r.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                "Source": r.source_type,
                "Emotion": r.emotion,
                "Confidence": f"{r.confidence:.2%}",
                "Faces": r.face_count
            } for r in records]
            
            df = pd.DataFrame(records_data)
            st.dataframe(df, use_container_width=True)
        
    except Exception as e:
        st.error(f"❌ Error loading analytics: {str(e)}")
        logger.error(f"Analytics error: {str(e)}")

# ============================================================================
# FOOTER
# ============================================================================
st.divider()
st.markdown("""
<div style='text-align: center; color: gray; font-size: 12px;'>
    <p>Emotion Detection System v1.0 | Powered by TensorFlow & MediaPipe</p>
    <p>Session ID: {}</p>
</div>
""".format(st.session_state.session_id), unsafe_allow_html=True)
