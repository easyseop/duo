from sqlalchemy.orm import Session
from app.db.database import SessionLocal, engine, Base
from app.models.orm import Member as MemberModel, Match as MatchModel
from app.models.schemas import Member, Match, MemberStatus
import json
import os

# Create Tables
Base.metadata.create_all(bind=engine)

class DBManager:
    def __init__(self):
        self.db = SessionLocal()
        self._migrate_json_if_needed()

    def _migrate_json_if_needed(self):
        json_path = "app/data/data.json"
        
        # Check if DB is empty
        if self.db.query(MemberModel).first():
            return
            
        if os.path.exists(json_path):
            print("Migrating JSON data to SQLite...")
            try:
                with open(json_path, "r") as f:
                    data = json.load(f)
                    
                for m_data in data.get("members", []):
                    # Convert Pydantic/JSON dict to ORM
                    # Tags list to JSON string
                    tags_str = json.dumps(m_data.get("tags", []))
                    m = MemberModel(
                        id=m_data["id"],
                        name=m_data["name"],
                        nickname=m_data.get("nickname"),
                        age=m_data["age"],
                        gender=m_data["gender"],
                        location=m_data["location"],
                        job=m_data["job"],
                        height=m_data.get("height"),
                        ideal_type=m_data.get("ideal_type"),
                        photo_url=m_data.get("photo_url"),
                        mbti=m_data.get("mbti"),
                        tags=tags_str,
                        status=m_data["status"],
                        private_notes=m_data.get("private_notes"),
                        created_at=datetime.fromisoformat(m_data["created_at"]) if "created_at" in m_data else None
                    )
                    self.db.add(m)
                    
                for mat_data in data.get("matches", []):
                    mat = MatchModel(
                        id=mat_data["id"],
                        source_member_id=mat_data["source_member_id"],
                        target_member_id=mat_data["target_member_id"],
                        status=mat_data["status"],
                        created_at=datetime.fromisoformat(mat_data["created_at"]) if "created_at" in mat_data else None,
                        updated_at=datetime.fromisoformat(mat_data["updated_at"]) if "updated_at" in mat_data else None
                    )
                    self.db.add(mat)
                
                self.db.commit()
                print("Migration complete.")
            except Exception as e:
                print(f"Migration failed: {e}")
                self.db.rollback()

    def get_db(self):
        return self.db

    # --- Member Operations ---
    def get_members(self) -> list[Member]:
        orm_members = self.db.query(MemberModel).all()
        # Convert ORM to Pydantic
        results = []
        for om in orm_members:
            m_dict = om.__dict__.copy()
            if om.tags:
                m_dict["tags"] = json.loads(om.tags)
            else:
                m_dict["tags"] = []
            results.append(Member.model_validate(m_dict))
        return results

    def get_member(self, member_id: str) -> Member | None:
        om = self.db.query(MemberModel).filter(MemberModel.id == member_id).first()
        if not om:
            return None
        m_dict = om.__dict__.copy()
        m_dict["tags"] = json.loads(om.tags) if om.tags else []
        return Member.model_validate(m_dict)

    def add_member(self, member: Member):
        tags_str = json.dumps(member.tags)
        db_member = MemberModel(
            id=member.id,
            name=member.name,
            nickname=member.nickname,
            age=member.age,
            gender=member.gender,
            location=member.location,
            job=member.job,
            height=member.height,
            ideal_type=member.ideal_type,
            photo_url=member.photo_url,
            mbti=member.mbti,
            tags=tags_str,
            status=member.status.value,
            private_notes=member.private_notes,
            created_at=member.created_at
        )
        self.db.add(db_member)
        self.db.commit()
        self.db.refresh(db_member)

    # --- Match Operations ---
    def get_matches(self) -> list[Match]:
        orm_matches = self.db.query(MatchModel).all()
        return [Match.model_validate(m) for m in orm_matches]
    
    def add_match(self, match: Match):
        db_match = MatchModel(
            id=match.id,
            source_member_id=match.source_member_id,
            target_member_id=match.target_member_id,
            status=match.status.value,
            created_at=match.created_at,
            updated_at=match.updated_at
        )
        self.db.add(db_match)
        self.db.commit()

    def check_match_exists(self, member_a_id: str, member_b_id: str) -> bool:
        # Check bi-directional
        # (A, B) or (B, A)
        exists = self.db.query(MatchModel).filter(
            ((MatchModel.source_member_id == member_a_id) & (MatchModel.target_member_id == member_b_id)) |
            ((MatchModel.source_member_id == member_b_id) & (MatchModel.target_member_id == member_a_id))
        ).first()
        return exists is not None

    def update_match_status(self, match_id: str, new_status: str):
         match = self.db.query(MatchModel).filter(MatchModel.id == match_id).first()
         if match:
             match.status = new_status
             self.db.commit()
             return True
         return False

from datetime import datetime
db_manager = DBManager()
