from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.db_models import Case
from sqlalchemy import func

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])

@router.get("/stats")
def get_dashboard_stats(db: Session = Depends(get_db)):
    """Get high-level analytics for the clinician dashboard"""
    total_cases = db.query(Case).count()
    critical_cases = db.query(Case).filter(Case.is_critical == True).count()
    pending_cases = db.query(Case).filter(Case.status == "pending_review").count()
    
    return {
        "total_cases": total_cases,
        "critical_cases": critical_cases,
        "pending_cases": pending_cases
    }

@router.get("/inbox")
def get_inbox_cases(db: Session = Depends(get_db)):
    """Get list of cases for review"""
    cases = db.query(Case).order_by(Case.created_at.desc()).limit(50).all()
    return cases
