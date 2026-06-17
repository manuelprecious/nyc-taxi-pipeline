FROM python:3.9-slim

WORKDIR /home/nyc-taxi-pipeline/ml-service

# Install system dependencies needed for compiling/running scientific packages (like CatBoost)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Install all compiled, mathematical, and geospatial pipeline requirements
RUN pip install --no-cache-dir \
    fastapi \
    uvicorn \
    pandas \
    pyarrow \
    catboost \
    scikit-learn \
    pydantic \
    numpy \
    holidays \
    geojson \
    geopandas \
    joblib

# Copy the entire directory layout into the container
COPY . .

# Expose the internal port your main_api.py listens on
EXPOSE 8000

# Run the FastAPI server pointing to main_api.py inside the api folder
CMD ["uvicorn", "api.main_api:app", "--host", "0.0.0.0", "--port", "8000"]