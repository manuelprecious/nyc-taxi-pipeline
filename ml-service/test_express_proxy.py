#!/usr/bin/env python3
import json
import requests

# 1. Aligned to your Express app's versioned mount point (/api/v1/inference)
# If your inference.routes.js binds the controller to router.post('/', ...), use option A.
# If your inference.routes.js binds it to router.post('/predict', ...), use option B.

EXPRESS_API_URL_OPTION_A = "http://127.0.0.1:5000/api/v1/inference"
EXPRESS_API_URL_OPTION_B = "http://127.0.0.1:5000/api/v1/inference/predict"

# Set this to the one that matches your router setup (Let's try Option B first, or switch if needed!)
TARGET_URL = EXPRESS_API_URL_OPTION_B

react_simulated_payload = {
    "pickup_latitude": 40.748817,
    "pickup_longitude": -73.985428,
    "dropoff_latitude": 40.801421,
    "dropoff_longitude": -73.955931,
    "passenger_count": 1,
    "trip_distance": 2.5,
    "lpep_pickup_datetime": "2026-06-16 16:00:00",
    "lpep_dropoff_datetime": "2026-06-16 16:15:00",
    "VendorID": 2,
    "store_and_fwd_flag": "N",
    "RatecodeID": 1,
    "payment_type": 1,
    "trip_type": 1
}

print("==================================================================")
print("🚀 FIRING PROXY DATA THROUGH THE VERSIONED EXPRESS LAYER")
print("==================================================================")
print(f"Targeting Express Gateway: {TARGET_URL}\n")

try:
    response = requests.post(TARGET_URL, json=react_simulated_payload, timeout=15)
    
    print(f"Express Server HTTP Status Code: {response.status_code}")
    
    if response.status_code == 200:
        print("\n🎉 SUCCESS! Express accepted, parsed, and successfully proxied the request.")
        print(json.dumps(response.json(), indent=4))
    else:
        print(f"\n❌ Gateway rejected the request. Status Code: {response.status_code}")
        print(f"Response Body: {response.text}")
        print("\n💡 TIP: If you still get a 404, look at routes/inference.routes.js to check if the route path is '/' or '/predict'.")
        
except requests.exceptions.ConnectionError:
    print("\n❌ CRITICAL: Express server connection refused. Verify port 5000 is open.")
print("==================================================================")