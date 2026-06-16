# ml-service/api/schemas/input_validation.py
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class FrontendRidePayload(BaseModel):
    """
    Production Input Validation Gate.
    Validates the raw GPS coordinates, timestamps, and structural metadata sent 
    by the frontend UI to match the exact requirements of the inference pipeline.
    """
    # === CORE FRONTEND INPUTS (GPS & PRIMITIVES) ===
    pickup_latitude: float = Field(
        ..., 
        description="GPS latitude coordinate of the trip origin point.",
        ge=40.0, 
        le=42.0,
        json_schema_extra={"example": 40.748817}
    )
    pickup_longitude: float = Field(
        ..., 
        description="GPS longitude coordinate of the trip origin point.",
        ge=-74.5, 
        le=-72.0,
        json_schema_extra={"example": -73.985428}
    )
    dropoff_latitude: float = Field(
        ..., 
        description="GPS latitude coordinate of the trip destination point.",
        ge=40.0, 
        le=42.0,
        json_schema_extra={"example": 40.801421}
    )
    dropoff_longitude: float = Field(
        ..., 
        description="GPS longitude coordinate of the trip destination point.",
        ge=-74.5, 
        le=-72.0,
        json_schema_extra={"example": -73.955931}
    )
    passenger_count: int = Field(
        ..., 
        description="Number of passengers assigned to the trip request.",
        ge=1, 
        le=6,
        json_schema_extra={"example": 1}
    )
    trip_distance: float = Field(
        ..., 
        description="The odometer or straight-line routing distance in miles.",
        ge=0.0,
        json_schema_extra={"example": 2.5}
    )
    lpep_pickup_datetime: datetime = Field(
        ..., 
        description="ISO 8601 string timestamp representation of the ride request pickup time.",
        json_schema_extra={"example": "2026-06-15T16:00:00"}
    )
    lpep_dropoff_datetime: datetime = Field(
        ..., 
        description="ISO 8601 string timestamp representation of the ride request dropoff time.",
        json_schema_extra={"example": "2026-06-15T16:15:00"}
    )

    # === METADATA FIELDS (WITH SAFE INFERENCE DEFAULTS) ===
    VendorID: int = Field(
        default=2,
        description="TLC Vendor Identifier identifier (e.g., 1=Creative, 2=VeriFone).",
        json_schema_extra={"example": 2}
    )
    store_and_fwd_flag: str = Field(
        default="N",
        description="Flag indicating if the trip record was stored in vehicle memory before sending.",
        json_schema_extra={"example": "N"}
    )
    RatecodeID: int = Field(
        default=1,
        description="Final rate code in effect (1=Standard rate, 2=JFK, etc.).",
        json_schema_extra={"example": 1}
    )
    payment_type: int = Field(
        default=1,
        description="Numeric code signifying how the passenger paid (1=Credit card, 2=Cash).",
        json_schema_extra={"example": 1}
    )
    trip_type: int = Field(
        default=1,
        description="Indicator for hail type (1=Street-hail, 2=Dispatch).",
        json_schema_extra={"example": 1}
    )

    # === DERIVED INT ZONE PACKAGES (OPTIONAL AT INGESTION GATE) ===
    PULocationID: Optional[int] = Field(
        default=None,
        description="TLC Taxi Zone ID for the pickup location. Automatically computed if omitted.",
        json_schema_extra={"example": 74}
    )
    DOLocationID: Optional[int] = Field(
        default=None,
        description="TLC Taxi Zone ID for the dropoff location. Automatically computed if omitted.",
        json_schema_extra={"example": 41}
    )

    class Config:
        populate_by_name = True