"""
MedGuard AI — Conversation Service
Manages stateful multi-turn conversations using a rule-based state machine.
"""
import uuid
import logging
import re
from typing import Dict
from backend.models import (
    SessionState, ConversationStage, ChatResponse, DrugInfo
)
from backend.services.embedding_service import EmbeddingService
from backend.services.search_service import SearchService

logger = logging.getLogger(__name__)


class ConversationService:
    """In-memory conversation state manager."""

    # Simple in-memory storage for demo purposes
    _sessions: Dict[str, SessionState] = {}

    @classmethod
    def get_session(cls, session_id: str) -> SessionState:
        """Get or create a session."""
        if not session_id or session_id not in cls._sessions:
            session_id = session_id or str(uuid.uuid4())
            cls._sessions[session_id] = SessionState(session_id=session_id)
            logger.info(f"Created new session: {session_id}")
        return cls._sessions[session_id]

    @classmethod
    def process_message(cls, session_id: str, message: str) -> ChatResponse:
        """Process a user message based on the current conversation stage."""
        session = cls.get_session(session_id)
        session.conversation_history.append({"role": "user", "content": message})

        # Process based on state machine
        if session.stage == ConversationStage.GREETING:
            response = cls._handle_greeting(session, message)
        elif session.stage == ConversationStage.DRUG_COLLECTION:
            response = cls._handle_drug_collection(session, message)
        elif session.stage == ConversationStage.SYMPTOM_COLLECTION:
            response = cls._handle_symptom_collection(session, message)
        elif session.stage == ConversationStage.SEVERITY_ASSESSMENT:
            response = cls._handle_severity_assessment(session, message)
        elif session.stage == ConversationStage.DEMOGRAPHICS:
            response = cls._handle_demographics(session, message)
        else:
            response = cls._handle_summary(session, message)

        session.conversation_history.append({"role": "bot", "content": response.bot_message})
        return response

    @classmethod
    def _handle_greeting(cls, session: SessionState, message: str) -> ChatResponse:
        session.stage = ConversationStage.DRUG_COLLECTION
        return ChatResponse(
            session_id=session.session_id,
            bot_message="Hello! I'm MedGuard AI, your pharmacovigilance assistant. I'm here to help you report side effects from your medication safely and securely. To begin, what is the name of the medication you took?",
            stage=session.stage
        )

    @classmethod
    def _handle_drug_collection(cls, session: SessionState, message: str) -> ChatResponse:
        # Extract potential drug name (very basic rule-based for now)
        drug_name = message.strip()
        
        # Add to session
        session.drugs.append(DrugInfo(name=drug_name))
        session.stage = ConversationStage.SYMPTOM_COLLECTION
        
        return ChatResponse(
            session_id=session.session_id,
            bot_message=f"Thank you. You took **{drug_name}**. Now, please describe the side effects or symptoms you are experiencing in your own words. (e.g., 'I have a severe headache and feel nauseous')",
            stage=session.stage
        )

    @classmethod
    def _handle_symptom_collection(cls, session: SessionState, message: str) -> ChatResponse:
        session.reported_symptoms.append(message)
        
        # Urgency Detection (Critical Flag)
        critical_keywords = ["cannot breathe", "can't breathe", "chest pain", "heart attack", "suicide", "stroke", "bleeding heavily", "unconscious"]
        if any(keyword in message.lower() for keyword in critical_keywords):
            session.is_critical = True
        
        # Perform ADR matching
        try:
            emb_service = EmbeddingService.get_instance()
            query_embedding = emb_service.encode_query(message)
            matches = SearchService.search_adrs(query_embedding, message, top_k=5)
            
            # Store the top matches in the session for the ICSR report
            session.matched_adrs.extend(matches)
            
            if session.is_critical:
                bot_msg = "⚠️ YOUR SYMPTOMS SOUND VERY SERIOUS AND POTENTIALLY LIFE-THREATENING. Please seek immediate emergency medical assistance (e.g., call 911). I have flagged this report as CRITICAL. To continue the report for your doctor, how long have you been experiencing this?"
            elif matches:
                bot_msg = "I've analyzed your symptoms and found some potential matches in our medical database (MedDRA). "
                bot_msg += "To help medical reviewers understand the severity, how serious are these symptoms? Did they cause you to seek medical attention, go to the hospital, or miss work?"
            else:
                bot_msg = "I couldn't find a direct match in our database for those specific words, but I've recorded them. How serious are these symptoms? Did they cause you to seek medical attention?"
                
        except Exception as e:
            logger.error(f"Error matching ADRs: {e}")
            bot_msg = "I've recorded your symptoms. To help medical reviewers understand the severity, how serious are these symptoms? Did they cause you to seek medical attention?"
            matches = []

        session.stage = ConversationStage.SEVERITY_ASSESSMENT
        return ChatResponse(
            session_id=session.session_id,
            bot_message=bot_msg,
            stage=session.stage,
            adr_matches=matches
        )

    @classmethod
    def _handle_severity_assessment(cls, session: SessionState, message: str) -> ChatResponse:
        session.severity = message
        session.stage = ConversationStage.DEMOGRAPHICS
        
        return ChatResponse(
            session_id=session.session_id,
            bot_message="Got it. Finally, to complete the safety report, could you provide your age and biological sex? (You can also skip this if you prefer).",
            stage=session.stage
        )

    @classmethod
    def _handle_demographics(cls, session: SessionState, message: str) -> ChatResponse:
        # Simple extraction
        if "skip" not in message.lower() and "no" not in message.lower():
            # Basic parsing for age (looking for 1-3 digit numbers)
            age_match = re.search(r'\b(\d{1,3})\b', message)
            if age_match:
                session.patient.age = age_match.group(1)
            
            # Basic parsing for sex
            if re.search(r'\b(female|woman|girl|f)\b', message, re.IGNORECASE):
                session.patient.sex = "Female"
            elif re.search(r'\b(male|man|boy|m)\b', message, re.IGNORECASE):
                session.patient.sex = "Male"

        session.stage = ConversationStage.SUMMARY
        
        return ChatResponse(
            session_id=session.session_id,
            bot_message="Thank you for providing all the information. I have compiled a formal Individual Case Safety Report (ICSR) which can be submitted to regulatory authorities like the FDA or WHO.",
            stage=session.stage,
            icsr_available=True
        )

    @classmethod
    def _handle_summary(cls, session: SessionState, message: str) -> ChatResponse:
        return ChatResponse(
            session_id=session.session_id,
            bot_message="Your report has been completed. If you have new symptoms, please start a new session. Always consult a healthcare professional for medical advice.",
            stage=session.stage,
            icsr_available=True
        )
