"""SQLAlchemy Database Models for PathFinder One."""
from sqlalchemy import Column, Integer, String, Float, Boolean, Text, ForeignKey, DateTime, Index
from sqlalchemy.orm import relationship
from datetime import datetime
from database.config import Base


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(200))
    location = Column(String(100), default="India")
    experience_years = Column(Integer, default=0)
    education_level = Column(String(50))
    current_role = Column(String(200))
    login_provider = Column(String(50), default="email")  # email, google, facebook
    profile_photo = Column(String(500), default="")
    voice_preference = Column(String(20), default="female")  # male, female
    theme_preference = Column(String(20), default="dark")  # dark, light
    created_at = Column(DateTime, default=datetime.utcnow)
    
    skills = relationship("UserSkill", back_populates="user", cascade="all, delete-orphan")
    interests = relationship("UserInterest", back_populates="user", cascade="all, delete-orphan")
    personality = relationship("UserPersonality", back_populates="user", uselist=False, cascade="all, delete-orphan")
    recommendations = relationship("Recommendation", back_populates="user", cascade="all, delete-orphan")


class UserSkill(Base):
    __tablename__ = "user_skills"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    skill_name = Column(String(100), nullable=False)
    proficiency = Column(Integer, default=5)  # 1-10
    user = relationship("User", back_populates="skills")
    __table_args__ = (Index("idx_user_skills", "user_id", "skill_name"),)


class UserInterest(Base):
    __tablename__ = "user_interests"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    interest = Column(String(200), nullable=False)
    weight = Column(Float, default=1.0)
    user = relationship("User", back_populates="interests")


class UserPersonality(Base):
    __tablename__ = "user_personality"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    openness = Column(Float, default=0.5)
    conscientiousness = Column(Float, default=0.5)
    extraversion = Column(Float, default=0.5)
    agreeableness = Column(Float, default=0.5)
    neuroticism = Column(Float, default=0.5)
    user = relationship("User", back_populates="personality")


class CareerRole(Base):
    __tablename__ = "career_roles"
    id = Column(Integer, primary_key=True, index=True)
    career_name = Column(String(200), nullable=False, index=True)
    industry = Column(String(100), index=True)
    education_level = Column(String(50))
    remote_possible = Column(String(10))
    experience_level = Column(String(20))
    avg_salary_lpa = Column(Float)
    min_salary_lpa = Column(Float)
    max_salary_lpa = Column(Float)
    demand_score = Column(Integer)
    growth_score = Column(Integer)
    automation_risk = Column(Integer)
    
    skills = relationship("CareerSkill", back_populates="career", cascade="all, delete-orphan")
    __table_args__ = (Index("idx_career_industry", "industry"),)


class CareerSkill(Base):
    __tablename__ = "career_skills"
    id = Column(Integer, primary_key=True)
    career_id = Column(Integer, ForeignKey("career_roles.id"), nullable=False)
    skill_name = Column(String(100), nullable=False)
    importance_weight = Column(Integer, default=5)
    category = Column(String(20))
    career = relationship("CareerRole", back_populates="skills")
    __table_args__ = (Index("idx_cs_career", "career_id"),)


class MarketTrend(Base):
    __tablename__ = "market_trends"
    id = Column(Integer, primary_key=True)
    career_id = Column(Integer, index=True)
    career_name = Column(String(200))
    region = Column(String(50))
    demand_score = Column(Integer)
    salary_low_lpa = Column(Float)
    salary_high_lpa = Column(Float)
    projected_growth_5yr = Column(Integer)


class PersonalityProfile(Base):
    __tablename__ = "personality_profiles"
    id = Column(Integer, primary_key=True)
    career_id = Column(Integer, index=True)
    career_name = Column(String(200))
    openness = Column(Float)
    conscientiousness = Column(Float)
    extraversion = Column(Float)
    agreeableness = Column(Float)
    neuroticism = Column(Float)


class EducationPath(Base):
    __tablename__ = "education_paths"
    id = Column(Integer, primary_key=True)
    career_id = Column(Integer, index=True)
    career_name = Column(String(200))
    degree_required = Column(String(100))
    top_certifications = Column(Text)
    recommended_courses = Column(Text)
    estimated_learning_months = Column(Integer)


class Recommendation(Base):
    __tablename__ = "recommendations"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    career_id = Column(Integer)
    career_name = Column(String(200))
    match_score = Column(Float)
    skill_match = Column(Float)
    personality_match = Column(Float)
    demand_boost = Column(Float)
    explanation = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    user = relationship("User", back_populates="recommendations")
