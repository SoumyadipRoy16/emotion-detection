"""
Streamlit Page 4: Analytics Dashboard
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from src.database.db_manager import get_database_manager
from src.config import EMOTION_EMOJIS, EMOTION_CLASSES
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

st.set_page_config(
    page_title="Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Analytics Dashboard")
st.markdown("Comprehensive analytics of all emotion detection sessions")

# ============================================================================
# SIDEBAR FILTERS
# ============================================================================
with st.sidebar:
    st.header("Filters")
    
    date_range = st.date_input(
        "Date Range",
        value=[datetime.now() - timedelta(days=30), datetime.now()],
        max_value=datetime.now()
    )
    
    source_filter = st.multiselect(
        "Detection Source",
        ["live", "image", "video"],
        default=["live", "image", "video"]
    )
    
    auto_refresh = st.checkbox("Auto-refresh every 30s", value=False)

# ============================================================================
# LOAD DATA
# ============================================================================
@st.cache_data(ttl=30 if auto_refresh else 3600)
def load_analytics_data():
    """Load analytics data from database"""
    try:
        db = get_database_manager()
        records = db.get_emotion_records(limit=1000)
        overall_stats = db.get_statistics_by_emotion()
        
        return records, overall_stats
    except Exception as e:
        logger.error(f"Failed to load analytics: {str(e)}")
        return [], {}

records, overall_stats = load_analytics_data()

if not records:
    st.warning("No data available. Start detecting emotions to see analytics.")
else:
    # Convert to DataFrame
    records_data = [{
        "timestamp": r.timestamp,
        "source_type": r.source_type,
        "emotion": r.emotion,
        "confidence": r.confidence,
        "face_count": r.face_count
    } for r in records]
    
    df = pd.DataFrame(records_data)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    
    # Apply filters
    if source_filter:
        df = df[df["source_type"].isin(source_filter)]
    
    # ========================================================================
    # KEY METRICS
    # ========================================================================
    st.subheader("📈 Key Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Detections", len(df))
    
    with col2:
        st.metric("Average Confidence", f"{df['confidence'].mean():.2%}")
    
    with col3:
        st.metric("Total Faces Analyzed", int(df['face_count'].sum()))
    
    with col4:
        st.metric("Detection Sources", df['source_type'].nunique())
    
    st.divider()
    
    # ========================================================================
    # EMOTION DISTRIBUTION
    # ========================================================================
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("😊 Emotion Distribution")
        
        emotion_counts = df['emotion'].value_counts()
        
        fig = px.pie(
            values=emotion_counts.values,
            names=emotion_counts.index,
            title="Emotion Breakdown",
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Top Emotions")
        
        for emotion, count in emotion_counts.head(5).items():
            emoji = EMOTION_EMOJIS.get(emotion, "")
            percentage = (count / len(df) * 100)
            st.write(f"{emoji} **{emotion}**: {count} ({percentage:.1f}%)")
    
    # ========================================================================
    # DETECTION TIMELINE
    # ========================================================================
    st.subheader("📊 Detection Timeline")
    
    # Group by date
    df['date'] = df['timestamp'].dt.date
    daily_counts = df.groupby(['date', 'emotion']).size().unstack(fill_value=0)
    
    fig = go.Figure()
    
    for emotion in daily_counts.columns:
        fig.add_trace(go.Scatter(
            x=daily_counts.index,
            y=daily_counts[emotion],
            mode='lines+markers',
            name=f"{EMOTION_EMOJIS.get(emotion, '')} {emotion}"
        ))
    
    fig.update_layout(
        title="Emotion Detections Over Time",
        xaxis_title="Date",
        yaxis_title="Number of Detections",
        hovermode="x unified"
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # ========================================================================
    # SOURCE BREAKDOWN
    # ========================================================================
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Detection Source Breakdown")
        
        source_counts = df['source_type'].value_counts()
        fig = px.bar(
            x=source_counts.index,
            y=source_counts.values,
            labels={'x': 'Source', 'y': 'Count'},
            title="Detections by Source"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Confidence Distribution")
        
        fig = px.histogram(
            df,
            x='confidence',
            nbins=20,
            title="Confidence Score Distribution",
            labels={'confidence': 'Confidence Score', 'count': 'Frequency'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # ========================================================================
    # EMOTION CONFIDENCE ANALYSIS
    # ========================================================================
    st.subheader("🎯 Emotion Confidence Analysis")
    
    emotion_confidence = df.groupby('emotion')['confidence'].agg(['mean', 'std', 'min', 'max', 'count']).reset_index()
    emotion_confidence.columns = ['Emotion', 'Mean', 'Std Dev', 'Min', 'Max', 'Count']
    
    # Add emoji
    emotion_confidence['Emotion'] = emotion_confidence['Emotion'].apply(
        lambda e: f"{EMOTION_EMOJIS.get(e, '')} {e}"
    )
    
    fig = px.bar(
        emotion_confidence.sort_values('Mean', ascending=False),
        x='Emotion',
        y='Mean',
        error_y='Std Dev',
        title="Average Confidence by Emotion",
        labels={'Mean': 'Average Confidence'}
    )
    st.plotly_chart(fig, use_container_width=True)
    
    st.dataframe(emotion_confidence, use_container_width=True)
    
    # ========================================================================
    # DETAILED RECORDS TABLE
    # ========================================================================
    st.subheader("📋 Detailed Records")
    
    # Format display dataframe
    display_df = df.copy()
    display_df['timestamp'] = display_df['timestamp'].dt.strftime('%Y-%m-%d %H:%M:%S')
    display_df['confidence'] = display_df['confidence'].apply(lambda x: f"{x:.2%}")
    display_df = display_df.sort_values('timestamp', ascending=False)
    
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )
    
    # ========================================================================
    # EXPORT OPTIONS
    # ========================================================================
    st.subheader("📥 Export Data")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        csv = df.to_csv(index=False)
        st.download_button(
            label="Download as CSV",
            data=csv,
            file_name=f"emotion_analytics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
    
    with col2:
        # Create JSON export
        json_data = df.to_json(orient='records', date_format='iso')
        st.download_button(
            label="Download as JSON",
            data=json_data,
            file_name=f"emotion_analytics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )
    
    with col3:
        # Summary statistics
        summary = f"""
Emotion Detection Analytics Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

SUMMARY STATISTICS
- Total Detections: {len(df)}
- Average Confidence: {df['confidence'].mean():.2%}
- Total Faces: {int(df['face_count'].sum())}
- Date Range: {df['timestamp'].min().date()} to {df['timestamp'].max().date()}

EMOTION DISTRIBUTION
"""
        
        for emotion, count in df['emotion'].value_counts().items():
            summary += f"- {emotion}: {count} ({count/len(df)*100:.1f}%)\n"
        
        st.download_button(
            label="Download Summary Report",
            data=summary,
            file_name=f"emotion_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            mime="text/plain"
        )
    
    # ========================================================================
    # REFRESH INFO
    # ========================================================================
    st.divider()
    st.caption(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
