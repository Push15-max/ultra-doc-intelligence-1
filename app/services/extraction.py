import json
import logging
import time
import re
from google import genai
from google.genai import errors as genai_errors
from pydantic import BaseModel
from typing import Optional
from app.core import config

logger = logging.getLogger(__name__)

# Initialize client using config
client = genai.Client(api_key=config.GOOGLE_API_KEY)

class ShipmentData(BaseModel):
    Shipment_id: Optional[str] = None
    shipper: Optional[str] = None
    consignee: Optional[str] = None
    pickup_datetime: Optional[str] = None
    delivery_datetime: Optional[str] = None
    equipment_type: Optional[str] = None
    mode: Optional[str] = None
    rate: Optional[str] = None
    currency: Optional[str] = None
    weight: Optional[str] = None
    carrier_name: Optional[str] = None

def _extract_retry_delay(error_message: str) -> int:
    """Extract retry delay from error message or return default."""
    match = re.search(r"retry[^0-9]*(\d+(?:\.\d+)?)\s*s", error_message, re.IGNORECASE)
    if match:
        return int(float(match.group(1))) + 1
    return 10

def extract_fields(text: str) -> dict:
    """
    Extract shipment fields using Gemini's structured output.
    Returns a dictionary of fields, with nulls for missing data.
    """
    prompt = f"""
    Extract structured shipment data from the document below.
    Document content:
    {text}
    """

    models = [config.EXTRACTION_MODEL, config.FALLBACK_MODEL]
    max_retries = 2

    for model in models:
        for attempt in range(1, max_retries + 1):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=[prompt],
                    config={
                        'response_mime_type': 'application/json',
                        'response_schema': ShipmentData,
                    }
                )
                
                if hasattr(response, 'parsed') and response.parsed:
                    return response.parsed.model_dump()
                else:
                    return json.loads(response.text)
                    
            except genai_errors.ClientError as e:
                status = getattr(e, "status_code", None) or getattr(e, "code", None)
                if status == 429:
                    delay = _extract_retry_delay(str(e))
                    logger.warning(f"[Extraction] 429 on {model} (attempt {attempt}). Waiting {delay}s...")
                    if attempt < max_retries:
                        time.sleep(delay)
                        continue
                logger.error(f"[Extraction] API Error {status} on {model}: {e}")
                break # Try next model
            except Exception as e:
                logger.error(f"[Extraction] Unexpected error on {model}: {e}")
                break # Try next model

    return {"error": "Structured extraction failed across all models due to quota or errors."}