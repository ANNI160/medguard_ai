"""
MedGuard AI — Embedding Generator
Generates and saves embeddings for parsed MedDRA terms using sentence-transformers.
"""
import os
import json
import logging
import numpy as np
from tqdm import tqdm
from sentence_transformers import SentenceTransformer
from backend.config import settings

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def generate_embeddings():
    """Generate E5 embeddings for MedDRA terms."""
    input_file = os.path.join(settings.DATA_DIR, "meddra_parsed.jsonl")
    output_embeddings = os.path.join(settings.DATA_DIR, "embeddings.npy")
    output_ids = os.path.join(settings.DATA_DIR, "embedding_ids.json")
    
    if not os.path.exists(input_file):
        logger.error(f"Parsed data not found at {input_file}. Run parse_meddra.py first.")
        return

    # Load records
    logger.info(f"Loading parsed data from {input_file}")
    records = []
    with open(input_file, 'r', encoding='utf-8') as f:
        for line in f:
            records.append(json.loads(line))
            
    logger.info(f"Loaded {len(records)} records. Preparing texts for embedding...")
    
    # Prepare texts according to E5 passage format: "passage: {text}"
    # We combine term name and synonyms for richer context
    texts = []
    term_ids = []
    
    for r in records:
        term_ids.append(r["term_id"])
        
        # Construct context string
        context = r["term_name"]
        if r.get("synonyms"):
            context += f". Synonyms: {r['synonyms']}"
        if r.get("preferred_term") and r.get("term_type") == "LLT":
            context += f". Preferred Term: {r['preferred_term']}"
            
        # Add E5 passage prefix
        formatted_text = f"passage: {context}"
        texts.append(formatted_text)

    # Load model
    logger.info(f"Loading model: {settings.MODEL_NAME}")
    model = SentenceTransformer(settings.MODEL_NAME)
    
    # Generate embeddings in batches
    batch_size = 32
    logger.info(f"Generating embeddings for {len(texts)} terms (batch_size={batch_size})...")
    logger.info("This will take significant time on CPU!")
    
    embeddings = model.encode(
        texts,
        batch_size=batch_size,
        show_progress_bar=True,
        normalize_embeddings=True
    )
    
    # Convert to float32 numpy array
    embeddings = embeddings.astype(np.float32)
    
    # Save results
    logger.info(f"Saving embeddings to {output_embeddings}")
    np.save(output_embeddings, embeddings)
    
    logger.info(f"Saving IDs mapping to {output_ids}")
    with open(output_ids, 'w', encoding='utf-8') as f:
        json.dump(term_ids, f)
        
    logger.info("Embedding generation complete!")

if __name__ == "__main__":
    generate_embeddings()
