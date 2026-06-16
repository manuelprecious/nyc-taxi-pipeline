#!/usr/bin/env python3
import json
import requests

# Live FastAPI endpoint routing URL
API_URL = "http://127.0.0.1:8000/api/v1/predict/all"

# Pure production payload matching client application transmissions
# Stripped of all pre-engineered features to verify latent_engine.py execution
production_payload = {
    "VendorID": 2,
    "lpep_pickup_datetime": "2026-06-15 16:00:00",
    "lpep_dropoff_datetime": "2026-06-15 16:15:00",
    "store_and_fwd_flag": "N",
    "RatecodeID": 1,
    "PULocationID": 74,
    "DOLocationID": 41,
    "passenger_count": 1,
    "trip_distance": 2.5,
    "payment_type": 1,
    "trip_type": 1,
    
    # Raw GPS coordinates passed down to drive spatial lookups and calculations
    "pickup_latitude": 40.748817,
    "pickup_longitude": -73.985428,
    "dropoff_latitude": 40.801421,
    "dropoff_longitude": -73.955931
}

print("==================================================================")
print("📡 VERIFYING ENTRYPOINT WITH DYNAMIC SYSTEM HYDRATION")
print("==================================================================")
print(f"Target Gateway: {API_URL}")
print("Sending raw parameters to let LatentGmmEngine calculate features...")

try:
    # Transmit HTTP POST request to your FastAPI container loop
    response = requests.post(API_URL, json=production_payload, timeout=12)
    
    print(f"HTTP Server Status Code: {response.status_code}")
    
    if response.status_code == 200:
        print("\n🎉 PRODUCTION API LOOP VERIFIED. Final response vector map:")
        print(json.dumps(response.json(), indent=4))
    else:
        print(f"\n❌ Pipeline execution error downstream. Response detail:")
        print(response.text)
        
except requests.exceptions.ConnectionError:
    print("\n❌ Gateway Error: Connection refused. Verify main_api.py is listening on port 8000.")
except Exception as e:
    print(f"\n❌ Local execution exception: {str(e)}")
print("==================================================================")