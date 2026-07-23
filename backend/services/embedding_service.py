"""
MedGuard AI — Embedding Service
Wraps intfloat/multilingual-e5-large for query and passage encoding.
"""
import logging
import numpy as np
from sentence_transformers import SentenceTransformer
from backend.config import settings

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Singleton-style embedding service for the E5 multilingual model."""

    _instance = None
    _model = None

    @classmethod
    def get_instance(cls) -> "EmbeddingService":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def __init__(self):
        if EmbeddingService._model is None:
            logger.info(f"Loading embedding model: {settings.MODEL_NAME}")
            EmbeddingService._model = SentenceTransformer(settings.MODEL_NAME)
            logger.info("Embedding model loaded successfully")

    @property
    def model(self) -> SentenceTransformer:
        return EmbeddingService._model

    def encode_query(self, text: str) -> np.ndarray:
        """
        Encode a user query (symptom description) using E5 query format.
        E5 models require 'query: ' prefix for queries.
        """
        formatted = f"query: {text}"
        embedding = self.model.encode(formatted, normalize_embeddings=True)
        return embedding.astype(np.float32)

    def encode_passage(self, text: str) -> np.ndarray:
        """
        Encode a passage (MedDRA term + context) using E5 passage format.
        E5 models require 'passage: ' prefix for passages.
        """
        formatted = f"passage: {text}"
        embedding = self.model.encode(formatted, normalize_embeddings=True)
        return embedding.astype(np.float32)

    def encode_passages_batch(self, texts: list[str], batch_size: int = 32) -> np.ndarray:
        """Batch encode passages for bulk indexing."""
        formatted = [f"passage: {t}" for t in texts]
        embeddings = self.model.encode(
            formatted,
            normalize_embeddings=True,
            batch_size=batch_size,
            show_progress_bar=True
        )
        return embeddings.astype(np.float32)
