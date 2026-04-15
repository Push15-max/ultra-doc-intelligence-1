import os
import sys

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.services import extraction

test_text = """
SHIPMENT CONFIRMATION
ID: L-98234-X
Carrier: Antigravity Logistics
Shipper: Google Cloud HQ, Mountain View, CA
Consignee: Global Tech Hub, Bangalore, India
Mode: Air
Equipment: 40ft High Cube Container
Pickup Date: 2026-05-20 09:00 AM
Delivery Date: 2026-05-25 04:00 PM
Weight: 12,500 LBS
Rate: 4500
Currency: USD
"""

def test_extraction():
    print("Testing Structured Extraction...")
    res = extraction.extract_fields(test_text)
    print("Result:")
    import json
    print(json.dumps(res, indent=2))
    
    expected_fields = [
        "Shipment_id", "shipper", "consignee", "pickup_datetime", 
        "delivery_datetime", "equipment_type", "mode", "rate", 
        "currency", "weight", "carrier_name"
    ]
    
    missing = [f for f in expected_fields if f not in res]
    if missing:
        print(f"FAILED: Missing fields {missing}")
    else:
        print("SUCCESS: All fields present.")

if __name__ == "__main__":
    test_extraction()
