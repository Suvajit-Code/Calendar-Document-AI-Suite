"""Database models for Calendar, Documents, and User management."""
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Boolean, Text, Integer, Float, Enum, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
import enum

Base = declarative_base()


class User(Base):
    """User model."""
    __tablename__ = "users"

    id = Column(String, primary_key=True)
    email = Column(String, unique=True, index=True)
    full_name = Column(String)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    calendars = relationship("Calendar", back_populates="owner")
    events = relationship("Event", back_populates="owner")
    documents = relationship("Document", back_populates="owner")
    activity_logs = relationship("ActivityLog", back_populates="user")


class Calendar(Base):
    """Calendar model for managing calendars."""
    __tablename__ = "calendars"

    id = Column(String, primary_key=True)
    user_id = Column(String, ForeignKey("users.id"))
    name = Column(String, index=True)
    description = Column(Text, nullable=True)
    color = Column(String, default="#3B82F6")
    is_public = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    owner = relationship("User", back_populates="calendars")
    events = relationship("Event", back_populates="calendar")


class EventType(str, enum.Enum):
    """Event types."""
    MEETING = "meeting"
    TASK = "task"
    REMINDER = "reminder"
    DEADLINE = "deadline"
    PERSONAL = "personal"
    WORK = "work"


class Event(Base):
    """Event model for calendar scheduling."""
    __tablename__ = "events"

    id = Column(String, primary_key=True)
    calendar_id = Column(String, ForeignKey("calendars.id"))
    user_id = Column(String, ForeignKey("users.id"))
    title = Column(String, index=True)
    description = Column(Text, nullable=True)
    event_type = Column(Enum(EventType), default=EventType.PERSONAL)
    start_time = Column(DateTime, index=True)
    end_time = Column(DateTime, index=True)
    duration_minutes = Column(Integer, nullable=True)
    location = Column(String, nullable=True)
    is_all_day = Column(Boolean, default=False)
    
    # Advanced Scheduling
    recurrence_rule = Column(String, nullable=True)  # RRULE format
    recurrence_end = Column(DateTime, nullable=True)
    reminder_minutes = Column(Integer, default=15)
    is_recurring = Column(Boolean, default=False)
    parent_event_id = Column(String, nullable=True)
    
    # Attendees
    attendees = Column(String, nullable=True)  # JSON string of attendees
    max_attendees = Column(Integer, nullable=True)
    
    # Status
    is_cancelled = Column(Boolean, default=False)
    status = Column(String, default="scheduled")  # scheduled, in_progress, completed
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    calendar = relationship("Calendar", back_populates="events")
    owner = relationship("User", back_populates="events")


class Document(Base):
    """Document model for storing documents."""
    __tablename__ = "documents"

    id = Column(String, primary_key=True)
    user_id = Column(String, ForeignKey("users.id"))
    title = Column(String, index=True)
    description = Column(Text, nullable=True)
    file_name = Column(String)
    file_type = Column(String)  # pdf, docx, txt, etc.
    file_size = Column(Integer)
    file_path = Column(String)
    
    # Encryption
    is_encrypted = Column(Boolean, default=True)
    encryption_key = Column(String, nullable=True)
    
    # Content
    original_content = Column(Text, nullable=True)
    extracted_text = Column(Text, nullable=True)
    
    # AI Analysis
    summary = Column(Text, nullable=True)
    key_points = Column(Text, nullable=True)  # JSON string
    sentiment = Column(String, nullable=True)
    entities = Column(Text, nullable=True)  # JSON string
    language = Column(String, default="en")
    
    # Sharing
    is_public = Column(Boolean, default=False)
    shared_with = Column(Text, nullable=True)  # JSON string of user IDs
    
    # Metadata
    upload_date = Column(DateTime, default=datetime.utcnow)
    last_accessed = Column(DateTime, nullable=True)
    access_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    owner = relationship("User", back_populates="documents")


class ActivityLog(Base):
    """Activity log model for security and auditing."""
    __tablename__ = "activity_logs"

    id = Column(String, primary_key=True)
    user_id = Column(String, ForeignKey("users.id"))
    action = Column(String, index=True)  # login, logout, create, update, delete, download, share
    entity_type = Column(String)  # event, document, calendar, user
    entity_id = Column(String, index=True, nullable=True)
    details = Column(Text, nullable=True)  # JSON string of details
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    status = Column(String, default="success")  # success, failed
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    # Relationships
    user = relationship("User", back_populates="activity_logs")


class SharedFile(Base):
    """Shared file model for managing file sharing."""
    __tablename__ = "shared_files"

    id = Column(String, primary_key=True)
    document_id = Column(String, ForeignKey("documents.id"))
    shared_by = Column(String, ForeignKey("users.id"))
    shared_with = Column(String)  # User ID or email
    share_link = Column(String, unique=True)
    access_type = Column(String, default="view")  # view, download, edit
    expiration_date = Column(DateTime, nullable=True)
    password_protected = Column(Boolean, default=False)
    password_hash = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
