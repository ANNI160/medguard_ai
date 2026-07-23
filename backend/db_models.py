from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from backend.database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    role = Column(String, default="patient") # patient, clinician
    
    cases = relationship("Case", back_populates="user")

class Case(Base):
    __tablename__ = "cases"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, unique=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    patient_age = Column(String, nullable=True)
    patient_sex = Column(String, nullable=True)
    drugs = Column(JSON, default=list) # List of drugs
    symptoms = Column(JSON, default=list) # List of extracted symptoms
    mapped_adrs = Column(JSON, default=list) # OpenSearch mapped ADRs
    
    is_serious = Column(Boolean, default=False)
    is_critical = Column(Boolean, default=False) # NLP urgency flagged
    
    requires_follow_up = Column(Boolean, default=False)
    follow_up_date = Column(DateTime, nullable=True)
    ddi_warnings = Column(JSON, default=list) # OpenFDA Drug-Drug Interactions
    
    status = Column(String, default="pending_review") # pending_review, approved, exported
    narrative = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="cases")
