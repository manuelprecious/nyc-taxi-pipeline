#!/usr/bin/env python3
import json
import requests

API_URL = "http://127.0.0.1:8000/api/v1/predict/all"

# Exactly what the frontend client will transmit over the wire
frontend_payload = {
    "VendorID": 2,
    "lpep_pickup_datetime": "2026-06-15 16:00:00",
    "lpep_dropoff_datetime": "2026-06-15 16:15:00",
    "store_and_fwd_flag": "N",  # Accepted at the gate, safely ignored by the ML engine
    "RatecodeID": 1,
    "passenger_count": 1,
    "trip_distance": 2.5,
    "payment_type": 1,
    "trip_type": 1,
    
    # Raw GPS points - The engine will auto-calculate PULocationID and DOLocationID
    "pickup_latitude": 40.748817,
    "pickup_longitude": -73.985428,
    "dropoff_latitude": 40.801421,
    "dropoff_longitude": -73.955931
}

print("==================================================================")
print("📡 SIMULATING PURE FRONTEND APP PAYLOAD")
print("==================================================================")
print(f"Sending payload to: {API_URL}\n")
print(f"Payload Data Structure Sent:\n{json.dumps(frontend_payload, indent=2)}\n")

try:
    response = requests.post(API_URL, json=frontend_payload, timeout=12)
    print(f"Gateway HTTP Status Code: {response.status_code}")
    
    if response.status_code == 200:
        print("\n🎉 SUCCESS. The API accepted the payload and calculated all features:")
        print(json.dumps(response.json(), indent=4))
    else:
        print(f"\n❌ API Gateway Rejected the structure. Response:")
        print(response.text)
        
except requests.exceptions.ConnectionError:
    print("\n❌ Error: Connection refused. Is your main_api.py server running?")
print("==================================================================")