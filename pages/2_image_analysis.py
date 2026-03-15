"""
Streamlit Page 2: Image-based Emotion Analysis
"""

import streamlit as st
import cv2
import numpy as np
import pandas as pd
from src.processors.emotion_analyzer import get_emotion_analyzer
from src.database.db_manager import get_database_manager
from src.config import EMOTION_EMOJIS, EMOTION_COLORS
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

st.set_page_config(
    page_title="Image Analysis",
    page_icon="🖼️",
    layout="wide"
)

st.title("🖼️ Image-based Emotion Analysis")
st.markdown("Analyze emotions in static images. Upload single or multiple images.")

# ============================================================================
# SIDEBAR OPTIONS
# ============================================================================
with st.sidebar:
    st.header("Analysis Options")
    
    save_to_db = st.checkbox("Save Results to Database", value=True)
    show_all_predictions = st.checkbox("Show All Emotion Predictions", value=False)
    export_results = st.checkbox("Export Results as CSV", value=False)

# ============================================================================
# FILE UPLOAD
# ============================================================================
uploaded_files = st.file_uploader(
    "Upload images for emotion analysis",
    type=["jpg", "jpeg", "png", "bmp", "gif"],
    accept_multiple_files=True,
    help="Upload one or more images for emotion detection"
)

if uploaded_files:
    analyzer = get_emotion_analyzer()
    db = get_database_manager() if save_to_db else None
    
    results_list = []
    
    # Create progress bar
    progress_bar = st.progress(0)
    
    for idx, uploaded_file in enumerate(uploaded_files):
        try:
            # Load image
            image = cv2.imdecode(
                np.frombuffer(uploaded_file.read(), np.uint8),
                cv2.IMREAD_COLOR
            )
            
            # Analyze
            analysis = analyzer.analyze_frame(image)
            
            # Display results for each image
            st.subheader(f"📷 {uploaded_file.name}")
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.image(
                    cv2.cvtColor(analysis["frame_with_detections"], cv2.COLOR_BGR2RGB),
                    use_column_width=True
                )
            
            with col2:
                st.metric("Faces Detected", analysis["faces_detected"])
                
                if analysis["emotions"]:
                    st.subheader("Detected Emotions")
                    
                    for face_idx, emotion in enumerate(analysis["emotions"]):
                        emoji = EMOTION_EMOJIS.get(emotion["emotion"], "")
                        
                        with st.container():
                            c1, c2 = st.columns([1, 2])
                            with c1:
                                st.write(f"**Face {face_idx + 1}**")
                            with c2:
                                st.write(f"{emoji} {emotion['emotion']}")
                            
                            # Confidence bar
                            confidence = emotion["confidence"]
                            st.progress(confidence)
                            st.caption(f"{confidence:.2%}")
                        
                        # Store results
                        results_list.append({
                            "Image": uploaded_file.name,
                            "Face": face_idx + 1,
                            "Emotion": emotion["emotion"],
                            "Confidence": confidence
                        })
                        
                        # Save to database
                        if db:
                            db.save_emotion_record(
                                source_type="image",
                                emotion=emotion["emotion"],
                                confidence=emotion["confidence"],
                                face_count=analysis["faces_detected"],
                                source_path=uploaded_file.name
                            )
                        
                        # Show all predictions if enabled
                        if show_all_predictions:
                            st.write("All Emotion Predictions:")
                            pred_df = pd.DataFrame(
                                list(emotion["all_predictions"].items()),
                                columns=["Emotion", "Probability"]
                            ).sort_values("Probability", ascending=False)
                            st.bar_chart(pred_df.set_index("Emotion"))
                else:
                    st.warning("No faces detected in this image")
            
            st.divider()
            
            # Update progress
            progress_bar.progress((idx + 1) / len(uploaded_files))
            
        except Exception as e:
            st.error(f"Error analyzing {uploaded_file.name}: {str(e)}")
            logger.error(f"Image analysis error: {str(e)}")
    
    # ========================================================================
    # SUMMARY STATISTICS
    # ========================================================================
    if results_list:
        st.subheader("📊 Summary Statistics")
        
        results_df = pd.DataFrame(results_list)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Images Analyzed", len(uploaded_files))
        
        with col2:
            st.metric("Total Faces Detected", len(results_df))
        
        with col3:
            avg_confidence = results_df["Confidence"].mean()
            st.metric("Average Confidence", f"{avg_confidence:.2%}")
        
        # Emotion distribution
        st.subheader("Emotion Distribution")
        
        emotion_counts = results_df["Emotion"].value_counts()
        emotion_df = pd.DataFrame({
            "Emotion": emotion_counts.index,
            "Count": emotion_counts.values,
            "Percentage": (emotion_counts.values / len(results_df) * 100)
        })
        
        st.bar_chart(emotion_df.set_index("Emotion")[["Count"]])
        st.dataframe(emotion_df, use_container_width=True)
        
        # Export results
        if export_results:
            st.subheader("📥 Export Results")
            
            csv = results_df.to_csv(index=False)
            st.download_button(
                label="Download Results as CSV",
                data=csv,
                file_name="emotion_analysis_results.csv",
                mime="text/csv"
            )
        
        st.success(f"✓ Analysis complete! {len(results_df)} faces analyzed.")
