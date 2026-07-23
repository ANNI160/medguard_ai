import httpx
import logging

logger = logging.getLogger(__name__)

class OpenFDAService:
    """Service to interact with the OpenFDA API for Drug-Drug Interactions."""
    
    BASE_URL = "https://api.fda.gov/drug/event.json"

    @classmethod
    async def check_interactions(cls, drugs: list[str]) -> list[str]:
        """Check if a combination of drugs has known severe interactions reported."""
        if not drugs or len(drugs) < 2:
            return []
            
        warnings = []
        # Check pairs of drugs
        for i in range(len(drugs)):
            for j in range(i+1, len(drugs)):
                drug1 = drugs[i].strip().lower()
                drug2 = drugs[j].strip().lower()
                
                query = f'patient.drug.medicinalproduct:"{drug1}" AND patient.drug.medicinalproduct:"{drug2}"'
                
                try:
                    async with httpx.AsyncClient() as client:
                        # Fetch the top serious outcomes for this drug combo
                        response = await client.get(
                            f"{cls.BASE_URL}?search={query}&limit=1"
                        )
                        
                        if response.status_code == 200:
                            data = response.json()
                            if data.get("results"):
                                count = data["meta"]["results"]["total"]
                                if count > 50: # Arbitrary threshold for demo
                                    warnings.append(
                                        f"High risk interaction: {drug1.title()} and {drug2.title()} have {count} co-reported adverse events in FDA database."
                                    )
                except Exception as e:
                    logger.error(f"OpenFDA API error for {drug1}+{drug2}: {e}")
                    
        return warnings
