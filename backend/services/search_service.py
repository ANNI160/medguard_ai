"""
MedGuard AI — OpenSearch Search Service
Performs KNN vector search + BM25 hybrid search against the MedDRA index.
"""
import logging
from opensearchpy import OpenSearch
from backend.config import settings
from backend.models import ADRMatch

logger = logging.getLogger(__name__)


class SearchService:
    """Handles all OpenSearch interactions for ADR matching."""

    _client = None

    @classmethod
    def get_client(cls) -> OpenSearch:
        if cls._client is None:
            cls._client = OpenSearch(
                hosts=[{
                    "host": settings.OPENSEARCH_HOST,
                    "port": settings.OPENSEARCH_PORT
                }],
                http_compress=True,
                use_ssl=False,
                verify_certs=False,
                timeout=30,
            )
            logger.info(f"Connected to OpenSearch at {settings.OPENSEARCH_HOST}:{settings.OPENSEARCH_PORT}")
        return cls._client

    @classmethod
    def health_check(cls) -> bool:
        """Check if OpenSearch is reachable."""
        try:
            client = cls.get_client()
            info = client.cluster.health()
            return info.get("status") in ("green", "yellow")
        except Exception as e:
            logger.error(f"OpenSearch health check failed: {e}")
            return False

    @classmethod
    def search_adrs(cls, query_embedding, query_text: str, top_k: int = None) -> list[ADRMatch]:
        """
        Hybrid search: KNN vector search + BM25 keyword search.
        Combines semantic similarity with keyword matching for better precision.
        """
        if top_k is None:
            top_k = settings.TOP_K

        client = cls.get_client()

        # ── KNN Vector Search ────────────────────────────────────────
        knn_query = {
            "size": top_k,
            "query": {
                "bool": {
                    "should": [
                        {
                            "knn": {
                                "embedding": {
                                    "vector": query_embedding.tolist(),
                                    "k": top_k
                                }
                            }
                        },
                        {
                            "multi_match": {
                                "query": query_text,
                                "fields": ["term_name^3", "synonyms^2", "hierarchy_path"],
                                "type": "best_fields",
                                "boost": 0.3
                            }
                        }
                    ]
                }
            },
            "_source": {
                "excludes": ["embedding"]
            }
        }

        try:
            response = client.search(
                index=settings.OPENSEARCH_INDEX,
                body=knn_query
            )
        except Exception as e:
            logger.error(f"OpenSearch search failed: {e}")
            return []

        # ── Parse Results ────────────────────────────────────────────
        matches = []
        for hit in response["hits"]["hits"]:
            score = hit["_score"]
            src = hit["_source"]

            # Normalize score to 0-1 range (OpenSearch KNN scores can vary)
            normalized_score = min(score / 2.0, 1.0)

            if normalized_score < settings.SIMILARITY_THRESHOLD:
                continue

            match = ADRMatch(
                term_id=src.get("term_id", 0),
                term_name=src.get("term_name", ""),
                term_type=src.get("term_type", ""),
                preferred_term=src.get("preferred_term"),
                soc=src.get("soc"),
                hierarchy_path=src.get("hierarchy_path"),
                similarity_score=round(normalized_score, 4),
                synonyms=src.get("synonyms"),
            )
            matches.append(match)

        # Sort by similarity score descending
        matches.sort(key=lambda m: m.similarity_score, reverse=True)
        return matches[:top_k]

    @classmethod
    def get_index_stats(cls) -> dict:
        """Get index statistics."""
        try:
            client = cls.get_client()
            stats = client.indices.stats(index=settings.OPENSEARCH_INDEX)
            total_docs = stats["indices"][settings.OPENSEARCH_INDEX]["total"]["docs"]["count"]
            return {"total_documents": total_docs, "index": settings.OPENSEARCH_INDEX}
        except Exception as e:
            logger.error(f"Failed to get index stats: {e}")
            return {"error": str(e)}
