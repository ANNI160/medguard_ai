"""
MedGuard AI — Pydantic Models
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


# ── Conversation States ──────────────────────────────────────────────

class ConversationStage(str, Enum):
    GREETING = "greeting"
    DRUG_COLLECTION = "drug_collection"
    SYMPTOM_COLLECTION = "symptom_collection"
    SEVERITY_ASSESSMENT = "severity_assessment"
    DEMOGRAPHICS = "demographics"
    SUMMARY = "summary"
    COMPLETED = "completed"


# ── Chat Messages ────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    session_id: Optional[str] = None
    message: str = Field(..., min_length=1, max_length=2000)


class ADRMatch(BaseModel):
    term_id: int
    term_name: str
    term_type: str  # LLT, PT, HLT, HLGT, SOC
    preferred_term: Optional[str] = None
    soc: Optional[str] = None  # System Organ Class
    hierarchy_path: Optional[str] = None
    similarity_score: float
    synonyms: Optional[str] = None


class ChatResponse(BaseModel):
    session_id: str
    bot_message: str
    stage: ConversationStage
    adr_matches: list[ADRMatch] = []
    icsr_available: bool = False
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


# ── Session State ────────────────────────────────────────────────────

class DrugInfo(BaseModel):
    name: str
    dosage: Optional[str] = None
    route: Optional[str] = None
    start_date: Optional[str] = None
    indication: Optional[str] = None


class PatientInfo(BaseModel):
    age: Optional[str] = None
    sex: Optional[str] = None
    weight: Optional[str] = None


class SessionState(BaseModel):
    session_id: str
    stage: ConversationStage = ConversationStage.GREETING
    drugs: list[DrugInfo] = []
    reported_symptoms: list[str] = []
    matched_adrs: list[ADRMatch] = []
    severity: Optional[str] = None
    onset: Optional[str] = None
    outcome: Optional[str] = None
    patient: PatientInfo = PatientInfo()
    conversation_history: list[dict] = []
    is_critical: bool = False
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


# ── ICSR Report ──────────────────────────────────────────────────────

class ICSRReport(BaseModel):
    """Individual Case Safety Report per ICH E2B(R3) simplified format"""
    report_id: str
    report_type: str = "Spontaneous"
    report_date: str
    reporter_type: str = "Patient"
    reporter_country: str = "Unknown"

    # Patient
    patient_age: Optional[str] = None
    patient_sex: Optional[str] = None
    patient_weight: Optional[str] = None

    # Drugs
    suspect_drugs: list[DrugInfo] = []

    # Reactions
    reactions: list[dict] = []  # Each has: meddra_pt, meddra_code, meddra_soc, onset, outcome, severity

    # Narrative
    case_narrative: str = ""

    # Seriousness
    is_serious: bool = False
    seriousness_criteria: list[str] = []
