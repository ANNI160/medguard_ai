"""
MedGuard AI — Configuration
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    # OpenSearch
    OPENSEARCH_HOST: str = os.getenv("OPENSEARCH_HOST", "localhost")
    OPENSEARCH_PORT: int = int(os.getenv("OPENSEARCH_PORT", "9200"))
    OPENSEARCH_INDEX: str = os.getenv("OPENSEARCH_INDEX", "meddra_terms")

    # Embedding Model
    MODEL_NAME: str = os.getenv("MODEL_NAME", "intfloat/multilingual-e5-large")
    EMBEDDING_DIM: int = int(os.getenv("EMBEDDING_DIM", "1024"))

    # Search
    TOP_K: int = 10
    SIMILARITY_THRESHOLD: float = 0.55  # Minimum cosine similarity to consider a match

    # Backend
    BACKEND_HOST: str = os.getenv("BACKEND_HOST", "0.0.0.0")
    BACKEND_PORT: int = int(os.getenv("BACKEND_PORT", "8000"))

    # Paths
    BASE_DIR: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    DATA_DIR: str = os.path.join(BASE_DIR, "data_pipeline", "output")
    MEDDRA_FILE: str = os.path.join(BASE_DIR, "MEDDRA.xlsx")


settings = Settings()
