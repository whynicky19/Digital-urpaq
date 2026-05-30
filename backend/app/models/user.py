import enum
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Text, Boolean, DateTime, ForeignKey,
    Enum as SAEnum, JSON
)
from sqlalchemy.orm import relationship
from app.db.session import Base

ev = lambda x: [e.value for e in x]


class UserRole(str, enum.Enum):
    GUEST = "guest"
    STUDENT = "student"
    TEACHER = "teacher"
    ADMIN = "admin"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(255), nullable=False)
    age = Column(Integer, nullable=True)
    phone = Column(String(20), unique=True, nullable=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(SAEnum(UserRole, values_callable=ev), default=UserRole.STUDENT, nullable=False)
    avatar = Column(String(500), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    applications = relationship("Application", back_populates="user", foreign_keys="Application.user_id")
    teaching_circles = relationship("Circle", back_populates="teacher", foreign_keys="Circle.teacher_id")
    enrollments = relationship("Enrollment", back_populates="student")
    created_content = relationship("Content", back_populates="author")
    created_news = relationship("News", back_populates="author")


class CircleDirection(str, enum.Enum):
    TECHNICAL = "technical"
    CREATIVE = "creative"
    SPORTS = "sports"
    SCIENCE = "science"
    LANGUAGES = "languages"
    ART = "art"
    MUSIC = "music"
    OTHER = "other"


class CircleStatus(str, enum.Enum):
    OPEN = "open"
    CLOSED = "closed"
    PAUSED = "paused"


class Circle(Base):
    __tablename__ = "circles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    direction = Column(SAEnum(CircleDirection, values_callable=ev), nullable=False)
    age_min = Column(Integer, nullable=True)
    age_max = Column(Integer, nullable=True)
    teacher_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    schedule = Column(JSON, nullable=True)
    room = Column(String(100), nullable=True)
    total_slots = Column(Integer, default=20)
    status = Column(SAEnum(CircleStatus, values_callable=ev), default=CircleStatus.OPEN)
    image_url = Column(String(500), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    teacher = relationship("User", back_populates="teaching_circles", foreign_keys=[teacher_id])
    applications = relationship("Application", back_populates="circle")
    enrollments = relationship("Enrollment", back_populates="circle")
    content = relationship("Content", back_populates="circle")

    @property
    def enrolled_count(self):
        return len([e for e in self.enrollments if e.is_active])


class ApplicationStatus(str, enum.Enum):
    NEW = "new"
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    circle_id = Column(Integer, ForeignKey("circles.id"), nullable=False)
    student_name = Column(String(255), nullable=False)
    student_age = Column(Integer, nullable=False)
    contact_phone = Column(String(20), nullable=True)
    contact_email = Column(String(255), nullable=True)
    comment = Column(Text, nullable=True)
    status = Column(SAEnum(ApplicationStatus, values_callable=ev), default=ApplicationStatus.NEW)
    admin_comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="applications", foreign_keys=[user_id])
    circle = relationship("Circle", back_populates="applications")


class Enrollment(Base):
    __tablename__ = "enrollments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    circle_id = Column(Integer, ForeignKey("circles.id"), nullable=False)
    enrolled_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)

    student = relationship("User", back_populates="enrollments", foreign_keys=[user_id])
    circle = relationship("Circle", back_populates="enrollments")


class ContentType(str, enum.Enum):
    TEXT = "text"
    LINK = "link"
    FILE = "file"
    HOMEWORK = "homework"


class Content(Base):
    __tablename__ = "content"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(String(500), nullable=True)
    content = Column(Text, nullable=True)
    type = Column(SAEnum(ContentType, values_callable=ev), nullable=False, default=ContentType.TEXT)
    file_url = Column(String(500), nullable=True)
    url = Column(String(500), nullable=True)
    circle_id = Column(Integer, ForeignKey("circles.id"), nullable=True)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    is_public = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    circle = relationship("Circle", back_populates="content")
    author = relationship("User", back_populates="created_content")


class NewsType(str, enum.Enum):
    NEWS = "news"
    BANNER = "banner"
    ANNOUNCEMENT = "announcement"


class News(Base):
    __tablename__ = "news"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    type = Column(SAEnum(NewsType, values_callable=ev), default=NewsType.NEWS)
    image_url = Column(String(500), nullable=True)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    is_published = Column(Boolean, default=True)
    is_pinned = Column(Boolean, default=False)
    published_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    author = relationship("User", back_populates="created_news")