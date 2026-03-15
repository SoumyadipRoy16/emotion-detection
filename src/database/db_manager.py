"""
Database Manager for Emotion Detection System
Handles storing and retrieving emotion analysis results
"""

from sqlalchemy import create_engine, Column, String, Float, DateTime, Integer
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from datetime import datetime
from src.config import DATABASE_URL
from src.utils.logger import setup_logger
import json

logger = setup_logger(__name__)

# Create base class for ORM models
Base = declarative_base()


class EmotionRecord(Base):
    """Database model for emotion detection records"""
    __tablename__ = "emotion_records"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    source_type = Column(String(50))  # 'live', 'image', 'video'
    source_path = Column(String(255), nullable=True)
    emotion = Column(String(50))
    confidence = Column(Float)
    face_count = Column(Integer, default=1)
    extra_data = Column(String(1000), nullable=True)  # JSON string


class EmotionStatistics(Base):
    """Database model for emotion statistics"""
    __tablename__ = "emotion_statistics"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    session_id = Column(String(100))
    emotion = Column(String(50))
    count = Column(Integer)
    percentage = Column(Float)
    duration_seconds = Column(Float, nullable=True)


class DatabaseManager:
    """Manages database operations for emotion detection"""
    
    def __init__(self, database_url=None):
        """
        Initialize database manager
        
        Args:
            database_url: Database connection string
        """
        self.database_url = database_url or DATABASE_URL
        self.engine = None
        self.Session = None
        self._initialize_db()
    
    def _initialize_db(self):
        """Initialize database connection and create tables"""
        try:
            # Create engine
            if 'sqlite' in self.database_url:
                self.engine = create_engine(
                    self.database_url,
                    connect_args={"check_same_thread": False},
                    poolclass=StaticPool
                )
            else:
                self.engine = create_engine(self.database_url, echo=False)
            
            # Create tables
            Base.metadata.create_all(self.engine)
            
            # Create session factory
            self.Session = sessionmaker(bind=self.engine)
            
            logger.info(f"Database initialized: {self.database_url}")
            
        except Exception as e:
            logger.error(f"Database initialization failed: {str(e)}")
            raise
    
    def save_emotion_record(self, source_type, emotion, confidence, 
                           face_count=1, source_path=None, extra_data=None):
        """
        Save emotion detection record
        
        Args:
            source_type: Type of source ('live', 'image', 'video')
            emotion: Detected emotion
            confidence: Confidence score
            face_count: Number of faces detected
            source_path: Path to source file (if applicable)
            extra_data: Additional metadata as dict
            
        Returns:
            bool: True if successful
        """
        try:
            session = self.Session()
            
            record = EmotionRecord(
                source_type=source_type,
                emotion=emotion,
                confidence=float(confidence),
                face_count=face_count,
                source_path=source_path,
                extra_data=json.dumps(extra_data) if extra_data else None
            )
            
            session.add(record)
            session.commit()
            session.close()
            
            logger.debug(f"Emotion record saved: {emotion} ({confidence:.2f})")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save emotion record: {str(e)}")
            return False
    
    def save_session_statistics(self, session_id, emotion_stats, duration_seconds=None):
        """
        Save session statistics
        
        Args:
            session_id: Unique session identifier
            emotion_stats: Dictionary with emotion counts/percentages
            duration_seconds: Session duration
            
        Returns:
            bool: True if successful
        """
        try:
            session = self.Session()
            
            for emotion, percentage in emotion_stats.items():
                record = EmotionStatistics(
                    session_id=session_id,
                    emotion=emotion,
                    count=int(percentage * 100),
                    percentage=float(percentage),
                    duration_seconds=duration_seconds
                )
                session.add(record)
            
            session.commit()
            session.close()
            
            logger.debug(f"Session statistics saved for session: {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save session statistics: {str(e)}")
            return False
    
    def get_emotion_records(self, limit=100, source_type=None):
        """
        Retrieve emotion records
        
        Args:
            limit: Maximum number of records
            source_type: Filter by source type
            
        Returns:
            List of emotion records
        """
        try:
            session = self.Session()
            
            query = session.query(EmotionRecord)
            
            if source_type:
                query = query.filter(EmotionRecord.source_type == source_type)
            
            records = query.order_by(EmotionRecord.timestamp.desc()).limit(limit).all()
            session.close()
            
            return records
            
        except Exception as e:
            logger.error(f"Failed to retrieve emotion records: {str(e)}")
            return []
    
    def get_statistics_summary(self, session_id=None):
        """
        Get statistics summary
        
        Args:
            session_id: Optional session ID to filter
            
        Returns:
            dict: Statistics summary
        """
        try:
            session = self.Session()
            
            query = session.query(EmotionStatistics)
            
            if session_id:
                query = query.filter(EmotionStatistics.session_id == session_id)
            
            records = query.all()
            session.close()
            
            # Aggregate statistics
            summary = {}
            for record in records:
                if record.emotion not in summary:
                    summary[record.emotion] = {"count": 0, "percentage": 0}
                summary[record.emotion]["count"] += record.count
                summary[record.emotion]["percentage"] += record.percentage
            
            return summary
            
        except Exception as e:
            logger.error(f"Failed to retrieve statistics: {str(e)}")
            return {}
    
    def clear_old_records(self, days=30):
        """
        Clear old records from database
        
        Args:
            days: Delete records older than this many days
            
        Returns:
            int: Number of records deleted
        """
        try:
            from datetime import timedelta
            
            session = self.Session()
            
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            deleted = session.query(EmotionRecord).filter(
                EmotionRecord.timestamp < cutoff_date
            ).delete()
            
            session.commit()
            session.close()
            
            logger.info(f"Cleared {deleted} old records older than {days} days")
            return deleted
            
        except Exception as e:
            logger.error(f"Failed to clear old records: {str(e)}")
            return 0
    
    def get_statistics_by_emotion(self):
        """Get overall statistics by emotion"""
        try:
            session = self.Session()
            
            records = session.query(EmotionRecord).all()
            session.close()
            
            stats = {}
            for record in records:
                if record.emotion not in stats:
                    stats[record.emotion] = 0
                stats[record.emotion] += 1
            
            total = sum(stats.values())
            
            return {
                emotion: (count / total * 100) if total > 0 else 0
                for emotion, count in stats.items()
            }
            
        except Exception as e:
            logger.error(f"Failed to get emotion statistics: {str(e)}")
            return {}


# Global database instance
_db_instance = None


def get_database_manager():
    """Get or create database manager instance"""
    global _db_instance
    
    if _db_instance is None:
        _db_instance = DatabaseManager()
    
    return _db_instance
