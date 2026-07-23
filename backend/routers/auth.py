from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from backend.database import get_db
from backend.db_models import User

router = APIRouter(prefix="/api/auth", tags=["auth"])

class LoginRequest(BaseModel):
    username: str

class LoginResponse(BaseModel):
    id: int
    username: str
    role: str

@router.post("/login", response_model=LoginResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    """Simple login - creates user if they don't exist (for demo purposes)"""
    user = db.query(User).filter(User.username == request.username).first()
    
    if not user:
        # Auto-create for demo
        role = "clinician" if "doctor" in request.username.lower() or "admin" in request.username.lower() else "patient"
        user = User(username=request.username, role=role)
        db.add(user)
        db.commit()
        db.refresh(user)
        
    return user
