"""
MedGuard AI — Main FastAPI Application
"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.config import settings
from backend.models import ChatRequest, ChatResponse, ICSRReport
from backend.services.embedding_service import EmbeddingService
from backend.services.search_service import SearchService
from backend.services.conversation_service import ConversationService
from backend.services.icsr_service import ICSRService
from backend.database import get_db
from backend.db_models import Case
from sqlalchemy.orm import Session
from fastapi import Depends, Response
from backend.services.openfda_service import OpenFDAService
from backend.services.export_service import ExportService
from datetime import datetime, timedelta

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


from backend.database import engine
from backend.db_models import Base

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Load the embedding model into memory and initialize DB
    logger.info("Initializing MedGuard AI Backend...")
    try:
        # Create database tables
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created/verified.")
        
        # Initialize singleton
        EmbeddingService.get_instance()
        logger.info("Embedding model loaded successfully.")
    except Exception as e:
        logger.error(f"Failed to load embedding model: {e}")
    yield
    # Shutdown logic (if any)
    logger.info("Shutting down MedGuard AI Backend.")


app = FastAPI(
    title="MedGuard AI API",
    description="Pharmacovigilance Chatbot for ADR Detection",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for the frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development; restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


from backend.routers import auth, dashboard

app.include_router(auth.router)
app.include_router(dashboard.router)

@app.get("/health")
def health_check():
    """System health check."""
    os_status = SearchService.health_check()
    return {
        "status": "healthy" if os_status else "degraded",
        "opensearch": "connected" if os_status else "disconnected",
        "model": "loaded" if EmbeddingService._model is not None else "not loaded"
    }


@app.post("/api/chat", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest):
    """Handle a chat message from the user."""
    try:
        response = ConversationService.process_message(request.session_id, request.message)
        return response
    except Exception as e:
        logger.error(f"Error processing chat message: {e}")
        raise HTTPException(status_code=500, detail="Internal server error processing message")


@app.get("/api/icsr/{session_id}", response_model=ICSRReport)
async def get_icsr_endpoint(session_id: str, db: Session = Depends(get_db)):
    """Generate and retrieve the ICSR report for a completed session."""
    session = ConversationService.get_session(session_id)
    
    if not session.reported_symptoms:
        raise HTTPException(status_code=400, detail="No symptoms reported yet to generate ICSR.")
        
    try:
        report = await ICSRService.generate_report(session)
        
        # Save to SQLite Database
        existing_case = db.query(Case).filter(Case.session_id == session_id).first()
        if not existing_case:
            drug_names = [d.name for d in session.drugs]
            ddi_warnings = await OpenFDAService.check_interactions(drug_names)
            
            new_case = Case(
                session_id=session_id,
                patient_age=session.patient.age,
                patient_sex=session.patient.sex,
                drugs=drug_names,
                symptoms=session.reported_symptoms,
                mapped_adrs=[r["meddra_pt"] for r in report.reactions],
                is_serious=report.is_serious,
                is_critical=session.is_critical,
                requires_follow_up=session.is_critical,
                follow_up_date=datetime.utcnow() + timedelta(days=2) if session.is_critical else None,
                ddi_warnings=ddi_warnings,
                narrative=report.case_narrative,
                status="pending_review"
            )
            db.add(new_case)
            db.commit()
            
        return report
    except Exception as e:
        logger.error(f"Error generating ICSR: {e}")
        raise HTTPException(status_code=500, detail="Internal server error generating report")

@app.get("/api/export/xml/{session_id}")
def export_xml(session_id: str, db: Session = Depends(get_db)):
    case = db.query(Case).filter(Case.session_id == session_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    xml_data = ExportService.generate_e2b_xml(case)
    return Response(
        content=xml_data,
        media_type="application/xml",
        headers={"Content-Disposition": f"attachment; filename=ICSR_{session_id}.xml"}
    )

@app.get("/api/export/pdf/{session_id}")
def export_pdf(session_id: str, db: Session = Depends(get_db)):
    case = db.query(Case).filter(Case.session_id == session_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    pdf_data = ExportService.generate_pdf(case)
    return Response(
        content=pdf_data,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=ICSR_{session_id}.pdf"}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app:app", host=settings.BACKEND_HOST, port=settings.BACKEND_PORT, reload=True)
