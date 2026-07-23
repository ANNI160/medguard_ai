"""
MedGuard AI — MedDRA Parser
Parses MEDDRA.xlsx sheets and builds a unified hierarchy representation.
"""
import os
import json
import logging
import openpyxl
from tqdm import tqdm
from backend.config import settings

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def parse_meddra():
    """Parse MEDDRA.xlsx and build unified JSONL dataset."""
    meddra_path = settings.MEDDRA_FILE
    output_dir = settings.DATA_DIR
    os.makedirs(output_dir, exist_ok=True)
    output_file = os.path.join(output_dir, "meddra_parsed.jsonl")

    if not os.path.exists(meddra_path):
        logger.error(f"MEDDRA.xlsx not found at {meddra_path}")
        return

    logger.info(f"Loading workbook: {meddra_path} (this may take a minute)")
    wb = openpyxl.load_workbook(meddra_path, read_only=True, data_only=True)
    
    # Data structures
    id_to_name = {}
    id_to_type = {}
    dictionary_data = {}  # ID -> {synonyms, etc.}
    hierarchy = {}        # ID -> Parent ID
    
    # 1. Parse _ID2NAME
    logger.info("Parsing _ID2NAME sheet...")
    ws = wb["_ID2NAME"]
    for row in tqdm(ws.iter_rows(min_row=2, values_only=True), total=ws.max_row-1):
        if row[0] is not None:
            term_id = int(row[0])
            term_name = str(row[2]).strip('"').strip()
            id_to_name[term_id] = term_name

    # 2. Parse _ID2HIERARCHY
    logger.info("Parsing _ID2HIERARCHY sheet...")
    ws = wb["_ID2HIERARCHY"]
    for row in tqdm(ws.iter_rows(min_row=2, values_only=True), total=ws.max_row-1):
        if row[0] is not None:
            term_id = int(row[0])
            term_type = str(row[2]).strip()
            id_to_type[term_id] = term_type

    # 3. Parse _BROADER for hierarchy
    logger.info("Parsing _BROADER sheet...")
    ws = wb["_BROADER"]
    for row in tqdm(ws.iter_rows(min_row=2, values_only=True), total=ws.max_row-1):
        if row[0] is not None and row[2] is not None:
            child_id = int(row[0])
            parent_id = int(row[2])
            hierarchy[child_id] = parent_id

    # 4. Parse _DICTIONARY (mainly for synonyms)
    logger.info("Parsing _DICTIONARY sheet...")
    ws = wb["_DICTIONARY"]
    for row in tqdm(ws.iter_rows(min_row=2, values_only=True), total=ws.max_row-1):
        # Dictionary structure based on previous check: name, INDICATION, iri, curie, synonyms, onto_name
        name = row[0]
        curie_val = row[3]
        synonyms = row[4]
        
        if curie_val is not None:
            try:
                term_id = int(curie_val)
                dictionary_data[term_id] = {
                    "synonyms": str(synonyms) if synonyms else None
                }
            except ValueError:
                pass

    wb.close()

    # Function to trace path to root (SOC)
    def trace_hierarchy(start_id):
        path = []
        current = start_id
        while current in hierarchy:
            parent = hierarchy[current]
            p_name = id_to_name.get(parent, "Unknown")
            p_type = id_to_type.get(parent, "Unknown")
            path.append(f"{p_name} ({p_type})")
            current = parent
        return " -> ".join(path)

    # Build final records
    logger.info("Building unified records...")
    records = []
    
    # We only care about matching user symptoms to actual medical terms.
    # LLT (Lowest Level Term) and PT (Preferred Term) are the most useful.
    valid_types = {"LLT", "PT", "HLT"}
    
    for term_id, name in id_to_name.items():
        term_type = id_to_type.get(term_id, "Unknown")
        
        if term_type not in valid_types:
            continue
            
        dict_info = dictionary_data.get(term_id, {})
        
        # Determine Preferred Term (PT) if this is an LLT
        preferred_term = name if term_type == "PT" else None
        soc = None
        
        if term_type == "LLT":
            # Parent of LLT is usually PT
            parent_id = hierarchy.get(term_id)
            if parent_id and id_to_type.get(parent_id) == "PT":
                preferred_term = id_to_name.get(parent_id)

        # Trace full hierarchy path
        hierarchy_path = trace_hierarchy(term_id)
        
        # Try to extract SOC from hierarchy path
        if "SOC" in hierarchy_path:
            parts = [p.strip() for p in hierarchy_path.split("->")]
            for p in parts:
                if "(SOC)" in p:
                    soc = p.replace("(SOC)", "").strip()
                    break

        record = {
            "term_id": term_id,
            "term_name": name,
            "term_type": term_type,
            "preferred_term": preferred_term,
            "soc": soc,
            "hierarchy_path": hierarchy_path,
            "synonyms": dict_info.get("synonyms")
        }
        records.append(record)

    # Save to JSONL
    logger.info(f"Saving {len(records)} parsed records to {output_file}")
    with open(output_file, 'w', encoding='utf-8') as f:
        for r in records:
            f.write(json.dumps(r) + '\n')
            
    logger.info("Parsing complete.")

if __name__ == "__main__":
    parse_meddra()
