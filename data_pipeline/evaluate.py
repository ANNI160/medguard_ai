import json
import os
import sys
import logging
from typing import List, Dict

# Add parent directory to path to import backend modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from backend.services.embedding_service import EmbeddingService
from backend.services.search_service import SearchService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def evaluate():
    logger.info("Starting ML Evaluation on 20% Test Set...")
    
    test_file = 'data_pipeline/eval_data/test.json'
    if not os.path.exists(test_file):
        logger.error(f"Test dataset {test_file} not found.")
        return
        
    with open(test_file, 'r') as f:
        test_data = json.load(f)
        
    if not test_data:
        logger.error("Test dataset is empty.")
        return

    # Ensure services are initialized
    emb_service = EmbeddingService.get_instance()
    
    # Metrics
    total_queries = len(test_data)
    hits_at_1 = 0
    hits_at_5 = 0
    
    # For writing results to the dashboard
    eval_results = []
    
    for i, item in enumerate(test_data):
        query = item["patient_query"]
        ground_truth = item["ground_truth_pt"]
        
        # 1. Embed query
        query_vector = emb_service.encode_query(query)
        
        # 2. Search OpenSearch
        try:
            matches = SearchService.search_adrs(query_vector, query, top_k=5)
            returned_pts = [m.preferred_term or m.term_name for m in matches]
            
            # 3. Calculate metrics
            is_hit_1 = len(returned_pts) > 0 and returned_pts[0].lower() == ground_truth.lower()
            is_hit_5 = any(pt.lower() == ground_truth.lower() for pt in returned_pts)
            
            if is_hit_1:
                hits_at_1 += 1
            if is_hit_5:
                hits_at_5 += 1
                
            eval_results.append({
                "query": query,
                "ground_truth": ground_truth,
                "top_prediction": returned_pts[0] if returned_pts else "None",
                "success": is_hit_5
            })
            
        except Exception as e:
            logger.error(f"Search failed for query '{query}': {e}")
            
    # Final Metrics Calculation
    accuracy_at_1 = (hits_at_1 / total_queries) * 100
    recall_at_5 = (hits_at_5 / total_queries) * 100
    
    logger.info("=== EVALUATION RESULTS ===")
    logger.info(f"Total Test Queries: {total_queries}")
    logger.info(f"Precision@1 (Exact Top Match): {accuracy_at_1:.2f}%")
    logger.info(f"Recall@5 (Found in Top 5): {recall_at_5:.2f}%")
    
    # Save metrics to a file for the Dashboard to read
    metrics = {
        "precision_at_1": round(accuracy_at_1, 1),
        "recall_at_5": round(recall_at_5, 1),
        "total_test_samples": total_queries
    }
    
    with open('data_pipeline/eval_data/metrics.json', 'w') as f:
        json.dump(metrics, f, indent=4)
        
    logger.info("Saved metrics to data_pipeline/eval_data/metrics.json")

if __name__ == "__main__":
    evaluate()
