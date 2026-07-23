import os
import httpx
import logging
from backend.config import settings

logger = logging.getLogger(__name__)

class LLMService:
    """Service to generate ICSR clinical narratives using raw HTTP requests to LLM APIs."""
    
    @classmethod
    async def generate_narrative(cls, conversation_history: list[dict], patient_info: dict, drugs: list[str]) -> str:
        """Generates a clinical narrative from raw chat logs."""
        
        # Load API keys from environment
        from dotenv import load_dotenv
        load_dotenv()
        
        groq_key = os.getenv("GROQ_API_KEY")
        openai_key = os.getenv("OPENAI_API_KEY")
        
        if not groq_key and not openai_key:
            logger.warning("No LLM API keys found. Falling back to basic narrative.")
            return cls._fallback_narrative(patient_info, drugs, conversation_history)
            
        system_prompt = (
            "You are an expert pharmacovigilance specialist. Convert the following patient-chatbot conversation "
            "into a formal, objective, and dense Individual Case Safety Report (ICSR) clinical narrative. "
            "Focus purely on the medical facts, symptoms, timeline, and severity. Do not include pleasantries. "
            "Output ONLY the narrative text."
        )
        
        user_prompt = f"Patient Info: {patient_info}\nSuspect Drugs: {drugs}\n\nConversation:\n"
        for msg in conversation_history:
            user_prompt += f"{msg['role'].upper()}: {msg['content']}\n"
            
        payload = {
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.2,
            "max_tokens": 500
        }
        
        try:
            async with httpx.AsyncClient() as client:
                if groq_key and groq_key != "your_groq_key_here":
                    # Use Groq API directly
                    payload["model"] = "llama3-8b-8192"
                    headers = {"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"}
                    response = await client.post("https://api.groq.com/openai/v1/chat/completions", json=payload, headers=headers, timeout=10.0)
                else:
                    # Use OpenAI API directly
                    payload["model"] = "gpt-3.5-turbo"
                    headers = {"Authorization": f"Bearer {openai_key}", "Content-Type": "application/json"}
                    response = await client.post("https://api.openai.com/v1/chat/completions", json=payload, headers=headers, timeout=15.0)
                    
                response.raise_for_status()
                data = response.json()
                return data["choices"][0]["message"]["content"].strip()
                
        except Exception as e:
            logger.error(f"LLM API request failed: {e}")
            return cls._fallback_narrative(patient_info, drugs, conversation_history)

    @classmethod
    def _fallback_narrative(cls, patient_info: dict, drugs: list[str], conversation: list[dict]) -> str:
        """Fallback rule-based narrative if API fails or is not configured."""
        age = patient_info.get("age") or "unknown"
        sex = patient_info.get("sex") or "unknown"
        drug_names = ", ".join(drugs) if drugs else "unknown drugs"
        return f"A {age}-year-old {sex} patient reported adverse events after taking {drug_names}. Please review chat logs for detailed symptom description."
