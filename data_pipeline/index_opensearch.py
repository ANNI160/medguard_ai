"""
MedGuard AI — OpenSearch Indexer
Creates the index and bulk-indexes parsed MedDRA terms and their pre-computed embeddings.
"""
import os
import json
import logging
import numpy as np
from tqdm import tqdm
from opensearchpy import OpenSearch, helpers
from backend.config import settings

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def create_index(client: OpenSearch, index_name: str):
    """Create OpenSearch index with KNN vector field configuration."""
    if client.indices.exists(index=index_name):
        logger.info(f"Index '{index_name}' already exists. Deleting...")
        client.indices.delete(index=index_name)

    # Index settings for KNN HNSW
    index_body = {
        "settings": {
            "index": {
                "knn": True,
                "knn.algo_param.ef_search": 100,
                "refresh_interval": "1s"
            }
        },
        "mappings": {
            "properties": {
                "term_id": {"type": "integer"},
                "term_name": {"type": "text"},
                "term_type": {"type": "keyword"},
                "preferred_term": {"type": "text"},
                "soc": {"type": "keyword"},
                "hierarchy_path": {"type": "text"},
                "synonyms": {"type": "text"},
                "embedding": {
                    "type": "knn_vector",
                    "dimension": settings.EMBEDDING_DIM,
                    "method": {
                        "name": "hnsw",
                        "space_type": "cosinesimil",
                        "engine": "nmslib",
                        "parameters": {
                            "ef_construction": 128,
                            "m": 24
                        }
                    }
                }
            }
        }
    }

    logger.info(f"Creating index '{index_name}'...")
    client.indices.create(index=index_name, body=index_body)
    logger.info("Index created successfully.")


def bulk_index():
    """Load parsed data and embeddings, then bulk index into OpenSearch."""
    data_file = os.path.join(settings.DATA_DIR, "meddra_parsed.jsonl")
    emb_file = os.path.join(settings.DATA_DIR, "embeddings.npy")
    ids_file = os.path.join(settings.DATA_DIR, "embedding_ids.json")

    if not all(os.path.exists(f) for f in [data_file, emb_file, ids_file]):
        logger.error("Required data files not found. Run parse_meddra.py and generate_embeddings.py first.")
        return

    # Load data
    logger.info("Loading parsed records...")
    records_map = {}
    with open(data_file, 'r', encoding='utf-8') as f:
        for line in f:
            rec = json.loads(line)
            records_map[rec["term_id"]] = rec

    logger.info("Loading embeddings...")
    embeddings = np.load(emb_file)
    
    logger.info("Loading IDs mapping...")
    with open(ids_file, 'r', encoding='utf-8') as f:
        term_ids = json.load(f)

    if len(embeddings) != len(term_ids):
        logger.error(f"Mismatch: {len(embeddings)} embeddings vs {len(term_ids)} IDs.")
        return

    # Connect to OpenSearch
    client = OpenSearch(
        hosts=[{"host": settings.OPENSEARCH_HOST, "port": settings.OPENSEARCH_PORT}],
        http_compress=True,
        use_ssl=False,
        verify_certs=False
    )
    
    if not client.ping():
        logger.error("Could not connect to OpenSearch. Is Docker running?")
        return
        
    create_index(client, settings.OPENSEARCH_INDEX)

    # Prepare bulk generator
    def doc_generator():
        for i, term_id in enumerate(term_ids):
            rec = records_map.get(term_id)
            if not rec:
                continue
                
            # Add embedding to record
            doc = rec.copy()
            doc["embedding"] = embeddings[i].tolist()
            
            yield {
                "_index": settings.OPENSEARCH_INDEX,
                "_id": str(term_id),
                "_source": doc
            }

    # Execute bulk indexing
    logger.info(f"Starting bulk indexing of {len(term_ids)} documents...")
    try:
        success, failed = helpers.bulk(
            client,
            doc_generator(),
            chunk_size=500,
            max_retries=3,
            initial_backoff=2,
            request_timeout=60,
            stats_only=True
        )
        logger.info(f"Bulk indexing complete. Successfully indexed: {success}. Failed: {failed}")
    except Exception as e:
        logger.error(f"Bulk indexing failed: {e}")

if __name__ == "__main__":
    bulk_index()
