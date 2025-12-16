from fastapi import FastAPI, Request, File, UploadFile, Form
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, JSONResponse
import shutil
import os
from datetime import datetime

app = FastAPI(title="Matchmaking Admin Dashboard")

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# TEMPLATES
templates = Jinja2Templates(directory="app/templates")

from typing import List, Optional
from app.db.manager import db_manager
from app.models.schemas import Member, MemberStatus

# SEED DATA (for demo)
def seed_data():
    if not db_manager.get_members():
        print("Seeding initial data...")
        m1 = Member(name="김철수", nickname="철수", age=32, gender="남성", location="서울 강남", job="삼성전자 연구원", mbti="ISTJ", tags=["성실함", "키큼"], status=MemberStatus.ACTIVE)
        m2 = Member(name="이영희", nickname="영희", age=29, gender="여성", location="부산 해운대", job="공립학교 교사", mbti="ENFP", tags=["다정함", "애교많음"], status=MemberStatus.ACTIVE)
        m3 = Member(name="박민수", nickname="민수", age=35, gender="남성", location="서울 마포", job="대형 로펌 변호사", tags=["지적임", "능력남"], status=MemberStatus.MATCHING)
        
        db_manager.add_member(m1)
        db_manager.add_member(m2)
        db_manager.add_member(m3)
        
        # Seed Match
        from app.models.schemas import Match, MatchStatus
        db_manager.add_match(Match(source_member_id=m1.id, target_member_id=m2.id, status=MatchStatus.PROPOSED))

seed_data()

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "title": "Dashboard"})

@app.get("/members", response_class=HTMLResponse)
async def read_members(
    request: Request,
    gender: Optional[str] = None,
    status: Optional[str] = None,
    q: Optional[str] = None
):
    members = db_manager.get_members()
    
    # Filter Logic
    if gender:
        members = [m for m in members if m.gender == gender]
    if status:
        members = [m for m in members if m.status.value == status]
    if q:
        q = q.lower()
        members = [m for m in members if q in m.name.lower() or q in m.job.lower()]

    return templates.TemplateResponse("members.html", {
        "request": request,
        "title": "Inventory",
        "members": members
    })

@app.get("/profile/{member_id}", response_class=HTMLResponse)
async def read_profile_card(request: Request, member_id: str):
    member = db_manager.get_member(member_id)
    if not member:
        return HTMLResponse(content="Profile not found", status_code=404)
    
@app.get("/workflow", response_class=HTMLResponse)
async def read_workflow(request: Request):
    matches = db_manager.get_matches()
    members = {m.id: m for m in db_manager.get_members()}
    
    # Init empty board
    board = {
        "proposed": [],
        "accepted": [],
        "payment_pending": [],
        "completed": [] 
    }
    
    # Populate board
    for match in matches:
        source_name = members.get(match.source_member_id).name if match.source_member_id in members else "Unknown"
        target_name = members.get(match.target_member_id).name if match.target_member_id in members else "Unknown"
        
        item = {
            "id": match.id,
            "source_name": source_name,
            "target_name": target_name,
            "created_at": match.created_at,
            "status": match.status.value
        }
        
        status_key = match.status.value
        if status_key in board:
            board[status_key].append(item)
        else:
            if "other" not in board: board["other"] = []
            board["other"].append(item)

    return templates.TemplateResponse("workflow.html", {
        "request": request,
        "title": "Workflow",
        "board": board
    })

from pydantic import BaseModel
class StatusUpdate(BaseModel):
    status: str

@app.put("/api/matches/{match_id}/status")
async def update_match_status(match_id: str, update: StatusUpdate):
    success = db_manager.update_match_status(match_id, update.status)
    if success:
        return {"status": "updated"}
    return HTMLResponse(status_code=404)

@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    try:
        # Create unique filename
        filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{file.filename}"
        filepath = f"app/static/uploads/{filename}"
        
        with open(filepath, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        return {"url": f"/static/uploads/{filename}"}
    except Exception as e:
        return JSONResponse(status_code=500, content={"message": str(e)})

@app.post("/api/members")
async def create_member(member: Member):
    db_manager.add_member(member)
    return {"status": "success", "id": member.id}


