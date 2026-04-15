import requests
import os

API = "http://localhost:8000"

def test_upload():
    # Create a dummy txt file for testing if no pdf is handy
    with open("test.txt", "w") as f:
        f.write("Shipment ID: 12345. Shipper: ACME Corp. Consignee: Globex. Carrier: Speedy. Rate: 500 USD.")
    
    with open("test.txt", "rb") as f:
        res = requests.post(f"{API}/upload", files={"file": f})
        print("Upload Result:", res.json())

def test_ask():
    res = requests.post(f"{API}/ask", json={"question": "What is the carrier name?"})
    print("Ask Result:", res.json())

def test_extract():
    res = requests.post(f"{API}/extract")
    print("Extract Result:", res.json())

if __name__ == "__main__":
    try:
        test_upload()
        test_ask()
        test_extract()
    except Exception as e:
        print("Test failed:", e)
