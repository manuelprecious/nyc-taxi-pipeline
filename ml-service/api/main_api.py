# ml-service/api/main_api.py
import os
import sys
import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

# Resolve and inject root module lookup paths
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from api.schemas.input_validation import FrontendRidePayload
from api.services.inference_pipeline import SupervisedPredictorPool

# Instantiate stateless orchestrator components
predictor_pool = SupervisedPredictorPool()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Modern MLOps RAM Lifespan Manager.
    """
    print("\n🚀 All models are warm in memory and ready for inference!")
    yield
    print("\n[SHUTDOWN] Flushing active model memory hooks...")

app = FastAPI(
    title="NYC Taxi Production Monolith Inference Engine",
    description="Modular multi-tier serving gateway.",
    lifespan=lifespan
)

# 1. Main functional route
@app.post("/api/v1/predict/all")
async def process_unified_inference(payload: FrontendRidePayload):
    """
    Unified Inference Pipeline Endpoint.
    """
    try:
        predictions = predictor_pool.predict_all(payload)
        return {
            "status": "success",
            "data": predictions
        }
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Internal Inference Engine Operational Error: {str(e)}"
        )

# 2. Catch-all route to handle 404s gracefully
@app.api_route("/{path_name:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def catch_all_routes(request: Request, path_name: str):
    return JSONResponse(
        status_code=404,
        content={
            "status": "error",
            "message": f"Endpoint '/{path_name}' not found. The only active endpoint is '/api/v1/predict/all'."
        }
    )

if __name__ == "__main__":
    uvicorn.run("api.main_api:app", host="0.0.0.0", port=8000, reload=False)