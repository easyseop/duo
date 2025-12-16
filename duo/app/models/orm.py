from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.database import Base
import json

class Member(Base):
    __tablename__ = "members"

    id = Column(String, primary_key=True, index=True)
    name = Column(String)
    nickname = Column(String)
    age = Column(Integer)
    gender = Column(String)
    location = Column(String)
    job = Column(String)
    height = Column(Integer, nullable=True)
    ideal_type = Column(String, nullable=True)
    photo_url = Column(String, nullable=True)
    mbti = Column(String, nullable=True)
    tags = Column(Text) # JSON string
    status = Column(String)
    private_notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Match(Base):
    __tablename__ = "matches"

    id = Column(String, primary_key=True, index=True)
    source_member_id = Column(String, ForeignKey("members.id"))
    target_member_id = Column(String, ForeignKey("members.id"))
    status = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
