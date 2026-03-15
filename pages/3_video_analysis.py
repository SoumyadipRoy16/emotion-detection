"""
Streamlit Page 3: Video-based Emotion Analysis
"""

import streamlit as st
import cv2
import numpy as np
import pandas as pd
import tempfile
from src.processors.emotion_analyzer import get_emotion_analyzer
from src.database.db_manager import get_database_manager
from src.config import EMOTION_EMOJIS
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

st.set_page_config(
    page_title="Video Analysis",
    page_icon="🎬",
    layout="wide"
)

st.title("🎬 Video-based Emotion Analysis")
st.markdown("Analyze emotions across entire video files")

# ============================================================================
# SIDEBAR OPTIONS
# ============================================================================
with st.sidebar:
    st.header("Video Analysis Options")
    
    sample_rate = st.slider(
        "Sample Rate (process every nth frame)",
        1, 30, 5,
        help="Lower = more accurate but slower"
    )
    
    save_to_db = st.checkbox("Save Results to Database", value=True)
    export_results = st.checkbox("Generate Report", value=True)

# ============================================================================
# FILE UPLOAD
# ============================================================================
uploaded_video = st.file_uploader(
    "Upload a video file",
    type=["mp4", "avi", "mov", "mkv", "flv", "wmv"],
    help="Maximum 500MB"
)

if uploaded_video is not None:
    try:
        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp_file:
            tmp_file.write(uploaded_video.read())
            video_path = tmp_file.name
        
        st.info(f"📖 Analyzing video: {uploaded_video.name}")
        st.info(f"Sample rate: Every {sample_rate} frame(s)")
        
        # Analyze video
        analyzer = get_emotion_analyzer()
        db = get_database_manager() if save_to_db else None
        
        progress_bar = st.progress(0)
        progress_text = st.empty()
        
        results = analyzer.analyze_video(video_path, sample_rate=sample_rate)
        
        progress_bar.progress(100)
        progress_text.success("✓ Video analysis complete!")
        
        # ====================================================================
        # RESULTS DISPLAY
        # ====================================================================
        st.subheader("📊 Analysis Results")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Frames", results["total_frames"])
        
        with col2:
            st.metric("Frames Analyzed", results["frames_analyzed"])
        
        with col3:
            st.metric("Analysis Rate", 
                     f"{(results['frames_analyzed'] / max(results['total_frames'], 1) * 100):.1f}%")
        
        with col4:
            st.metric("Emotions Detected", len(results["emotions_detected"]))
        
        # ====================================================================
        # EMOTION TIMELINE
        # ====================================================================
        st.subheader("📈 Emotion Timeline")
        
        if results["emotions_detected"]:
            timeline_df = pd.DataFrame(results["emotions_detected"])
            
            # Create timeline visualization
            fig_data = []
            unique_emotions = timeline_df["emotion"].unique()
            
            for emotion in unique_emotions:
                emotion_frames = timeline_df[timeline_df["emotion"] == emotion]["frame"].tolist()
                fig_data.append({
                    "emotion": emotion,
                    "count": len(emotion_frames),
                    "frames": emotion_frames
                })
            
            # Display as timeline
            timeline_df_sorted = timeline_df.sort_values("frame")
            st.line_chart(
                timeline_df_sorted.groupby("frame")["emotion"].apply(
                    lambda x: (x == timeline_df_sorted["emotion"].iloc[0]).sum()
                )
            )
        
        # ====================================================================
        # EMOTION STATISTICS
        # ====================================================================
        st.subheader("📊 Emotion Distribution")
        
        if results["emotion_statistics"]:
            stats_df = pd.DataFrame(
                list(results["emotion_statistics"].items()),
                columns=["Emotion", "Percentage"]
            ).sort_values("Percentage", ascending=False)
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.bar_chart(stats_df.set_index("Emotion"))
            
            with col2:
                st.write("**Top Emotions:**")
                for emotion, pct in stats_df.head(3).values:
                    emoji = EMOTION_EMOJIS.get(emotion, "")
                    st.write(f"{emoji} {emotion}: {pct:.1f}%")
            
            # Detailed table
            st.dataframe(stats_df, use_container_width=True)
        else:
            st.warning("No emotions detected in this video")
        
        # ====================================================================
        # DETAILED DETECTIONS
        # ====================================================================
        if results["emotions_detected"]:
            st.subheader("🔍 Detailed Detection Log")
            
            detections_df = pd.DataFrame(results["emotions_detected"])
            
            if "frame" in detections_df.columns:
                detections_df = detections_df.sort_values("frame")
            
            st.dataframe(detections_df, use_container_width=True)
        
        # ====================================================================
        # EXPORT OPTIONS
        # ====================================================================
        if export_results:
            st.subheader("📥 Export Report")
            
            # Create comprehensive report
            report_text = f"""
# VIDEO EMOTION ANALYSIS REPORT
Generated: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}

## VIDEO INFORMATION
- **Filename:** {uploaded_video.name}
- **Total Frames:** {results['total_frames']}
- **Analyzed Frames:** {results['frames_analyzed']}
- **Analysis Rate:** {(results['frames_analyzed'] / max(results['total_frames'], 1) * 100):.1f}%

## EMOTION DISTRIBUTION
"""
            
            for emotion, percentage in sorted(results["emotion_statistics"].items(), 
                                            key=lambda x: x[1], reverse=True):
                report_text += f"- **{emotion}:** {percentage:.1f}%\n"
            
            report_text += f"\n## TOTAL DETECTIONS: {len(results['emotions_detected'])}\n"
            
            # Download options
            csv = pd.DataFrame(results["emotions_detected"]).to_csv(index=False)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.download_button(
                    label="📋 Download CSV Report",
                    data=csv,
                    file_name=f"video_analysis_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
            
            with col2:
                st.download_button(
                    label="📄 Download Text Report",
                    data=report_text,
                    file_name=f"video_analysis_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain"
                )
        
        # Save to database
        if save_to_db and results["emotions_detected"]:
            for detection in results["emotions_detected"]:
                db.save_emotion_record(
                    source_type="video",
                    emotion=detection["emotion"],
                    confidence=detection["confidence"],
                    source_path=uploaded_video.name
                )
            st.success(f"✓ {len(results['emotions_detected'])} detections saved to database")
        
    except Exception as e:
        st.error(f"Error analyzing video: {str(e)}")
        logger.error(f"Video analysis error: {str(e)}")
