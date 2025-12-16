from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum
import uuid

class MemberStatus(str, Enum):
    ACTIVE = "active"
    MATCHING = "matching"
    DATING = "dating"
    SUSPENDED = "suspended"

class MatchStatus(str, Enum):
    PROPOSED = "proposed"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    PAYMENT_PENDING = "payment_pending"
    COMPLETED = "completed"

class Member(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str # Real Name
    nickname: str # Shown in Profile Card
    age: int
    gender: str
    location: str
    job: str
    height: Optional[int] = None
    ideal_type: Optional[str] = None
    photo_url: Optional[str] = None
    mbti: Optional[str] = None
    tags: List[str] = []
    status: MemberStatus = MemberStatus.ACTIVE
    private_notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)

    class Config:
        from_attributes = True

class Match(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    source_member_id: str
    target_member_id: str
    status: MatchStatus = MatchStatus.PROPOSED
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    class Config:
        from_attributes = True

class DB(BaseModel):
    members: List[Member] = []
    matches: List[Match] = []
