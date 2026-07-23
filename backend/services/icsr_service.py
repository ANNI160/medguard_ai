"""
MedGuard AI — ICSR Service
Generates Individual Case Safety Reports (ICSR) from conversation state.
"""
import uuid
import datetime
from backend.models import SessionState, ICSRReport
from backend.services.llm_service import LLMService

class ICSRService:
    """Generates standard pharmacovigilance reports."""

    @staticmethod
    async def generate_report(session: SessionState) -> ICSRReport:
        """Convert a chat session into a structured ICSR report."""
        
        # Determine seriousness based on keywords
        is_serious = False
        criteria = []
        
        if session.severity:
            severity_lower = session.severity.lower()
            if any(w in severity_lower for w in ["hospital", "er", "emergency"]):
                is_serious = True
                criteria.append("Requires hospitalization")
            elif any(w in severity_lower for w in ["life-threatening", "died", "death"]):
                is_serious = True
                criteria.append("Life threatening")
            elif any(w in severity_lower for w in ["disabled", "disability", "incapacitated"]):
                is_serious = True
                criteria.append("Disabling")

        # Map matched ADRs to structured reaction list
        reactions = []
        for adr in session.matched_adrs:
            reactions.append({
                "meddra_pt": adr.preferred_term or adr.term_name,
                "meddra_code": str(adr.term_id),
                "meddra_soc": adr.soc or "Unknown",
                "similarity_score": adr.similarity_score,
                "onset": session.onset or "Unknown",
                "outcome": session.outcome or "Unknown",
                "severity": "Serious" if is_serious else "Non-serious"
            })

        # Remove duplicates based on MedDRA PT
        unique_reactions = []
        seen_pts = set()
        for r in reactions:
            if r["meddra_pt"] not in seen_pts:
                unique_reactions.append(r)
                seen_pts.add(r["meddra_pt"])

        # Construct case narrative
        # Use LLM Service to write a highly professional narrative
        drug_names = [d.name for d in session.drugs]
        patient_dict = {"age": session.patient.age, "sex": session.patient.sex}
        
        narrative = await LLMService.generate_narrative(
            conversation_history=session.conversation_history,
            patient_info=patient_dict,
            drugs=drug_names
        )

        return ICSRReport(
            report_id=f"MG-{uuid.uuid4().hex[:8].upper()}",
            report_date=datetime.datetime.utcnow().strftime("%Y-%m-%d"),
            patient_age=session.patient.age,
            patient_sex=session.patient.sex,
            patient_weight=session.patient.weight,
            suspect_drugs=session.drugs,
            reactions=unique_reactions,
            case_narrative=narrative,
            is_serious=is_serious,
            seriousness_criteria=criteria
        )
