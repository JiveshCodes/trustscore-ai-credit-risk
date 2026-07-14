import os
import json
import logging
from fastapi import APIRouter

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/schema", tags=["Schema Configuration"])

@router.get("")
def get_features_schema():
    """Retrieve the central ML features and target configuration schema."""
    current = os.path.dirname(os.path.abspath(__file__))
    # Robust parent path traversal to find 'ml/schema.json'
    for _ in range(5):
        candidate = os.path.join(current, "ml", "schema.json")
        if os.path.exists(candidate):
            try:
                with open(candidate, "r") as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Error reading schema file: {e}")
                return {"error": f"Failed to read schema config: {e}"}
        parent = os.path.dirname(current)
        if parent == current:
            break
        current = parent
        
    logger.error("schema.json could not be located in directory hierarchy.")
    return {"error": "schema.json file not found"}
