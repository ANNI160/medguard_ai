import json
from dicttoxml import dicttoxml
from fpdf import FPDF
from backend.db_models import Case
import io

class ExportService:
    
    @staticmethod
    def generate_e2b_xml(case: Case) -> bytes:
        """Generates an ICH E2B(R3) compliant XML file from a Case."""
        # This is a simplified E2B schema representation for demonstration
        e2b_dict = {
            "ichicsr": {
                "ichicsrmessageheader": {
                    "messagetype": "ichicsr",
                    "messageformatversion": "3.0",
                    "messageformatrelease": "2.0",
                    "messagenumb": case.session_id,
                    "messagesenderidentifier": "MedGuardAI_System",
                    "messagereceiveridentifier": "RegulatoryAuthority",
                    "messagedate": case.created_at.strftime("%Y%m%d%H%M%S")
                },
                "safetyreport": {
                    "safetyreportversion": "1",
                    "safetyreportid": case.session_id,
                    "primarysourcecountry": "US",
                    "occurcountry": "US",
                    "patient": {
                        "patientinitial": "UNKNOWN",
                        "patientonsetage": str(case.patient_age) if case.patient_age else "",
                        "patientsex": "1" if str(case.patient_sex).lower() == "male" else "2",
                        "reaction": [{"primarysourcereaction": sym, "reactionmeddrallt": pt} 
                                     for sym, pt in zip(case.symptoms, case.mapped_adrs + [""] * (len(case.symptoms) - len(case.mapped_adrs)))],
                        "drug": [{"medicinalproduct": d} for d in case.drugs]
                    },
                    "summary": {
                        "narrativeincludeclinical": case.narrative or ""
                    }
                }
            }
        }
        
        # Disable root wrapping and custom item names for a cleaner XML
        xml_bytes = dicttoxml(e2b_dict, custom_root='MCCI_IN200100UV01', attr_type=False)
        return xml_bytes

    @staticmethod
    def generate_pdf(case: Case) -> bytes:
        """Generates a professional PDF clinical report."""
        pdf = FPDF()
        pdf.add_page()
        
        # Header
        pdf.set_font("Helvetica", style="B", size=18)
        pdf.cell(0, 10, "MedGuard AI", ln=True, align="C")
        pdf.set_font("Helvetica", style="B", size=14)
        pdf.cell(0, 10, "Individual Case Safety Report (ICSR)", ln=True, align="C")
        pdf.ln(10)
        
        # Case Details
        pdf.set_font("Helvetica", style="B", size=12)
        pdf.cell(0, 8, "1. Report Details", ln=True)
        pdf.set_font("Helvetica", size=10)
        pdf.cell(0, 6, f"Report ID: {case.session_id}", ln=True)
        pdf.cell(0, 6, f"Date Created: {case.created_at.strftime('%Y-%m-%d %H:%M:%S')}", ln=True)
        pdf.cell(0, 6, f"Status: {case.status.upper()}", ln=True)
        pdf.cell(0, 6, f"Urgency Flag: {'CRITICAL' if case.is_critical else 'ROUTINE'}", ln=True)
        if case.requires_follow_up:
            pdf.cell(0, 6, f"Follow-up Date: {case.follow_up_date.strftime('%Y-%m-%d') if case.follow_up_date else 'Pending'}", ln=True)
        pdf.ln(5)
        
        # Patient Details
        pdf.set_font("Helvetica", style="B", size=12)
        pdf.cell(0, 8, "2. Patient Information", ln=True)
        pdf.set_font("Helvetica", size=10)
        pdf.cell(0, 6, f"Age: {case.patient_age or 'Unknown'}", ln=True)
        pdf.cell(0, 6, f"Sex: {case.patient_sex or 'Unknown'}", ln=True)
        pdf.ln(5)
        
        # Drugs
        pdf.set_font("Helvetica", style="B", size=12)
        pdf.cell(0, 8, "3. Suspect Drugs", ln=True)
        pdf.set_font("Helvetica", size=10)
        drugs_str = ", ".join(case.drugs) if case.drugs else "None reported"
        pdf.multi_cell(0, 6, drugs_str)
        
        if case.ddi_warnings:
            pdf.set_text_color(220, 53, 69) # Red
            pdf.set_font("Helvetica", style="B", size=10)
            pdf.cell(0, 6, "Drug Interaction Warnings:", ln=True)
            pdf.set_font("Helvetica", size=10)
            for warning in case.ddi_warnings:
                pdf.multi_cell(0, 6, f"- {warning}")
            pdf.set_text_color(0, 0, 0) # Reset to black
        pdf.ln(5)
        
        # Reactions
        pdf.set_font("Helvetica", style="B", size=12)
        pdf.cell(0, 8, "4. Adverse Reactions (MedDRA Mapped)", ln=True)
        pdf.set_font("Helvetica", size=10)
        mapped_str = ", ".join(case.mapped_adrs) if case.mapped_adrs else "None successfully mapped"
        pdf.multi_cell(0, 6, f"Patient Symptoms: {', '.join(case.symptoms)}")
        pdf.multi_cell(0, 6, f"MedDRA Terms: {mapped_str}")
        pdf.cell(0, 6, f"Serious Criteria: {'Yes' if case.is_serious else 'No'}", ln=True)
        pdf.ln(5)
        
        # Narrative
        pdf.set_font("Helvetica", style="B", size=12)
        pdf.cell(0, 8, "5. Clinical Narrative", ln=True)
        pdf.set_font("Helvetica", size=10)
        pdf.multi_cell(0, 6, case.narrative or "No narrative available.")
        pdf.ln(20)
        
        # Signature
        pdf.set_font("Helvetica", style="I", size=10)
        pdf.cell(0, 6, "___________________________________", ln=True)
        pdf.cell(0, 6, "Clinician Signature / Date", ln=True)
        
        # Output PDF to bytes
        pdf_bytes = pdf.output(dest='S')
        return pdf_bytes
