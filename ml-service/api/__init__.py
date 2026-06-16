# ml-service/api/__init__.py
import os
import sys

# Architectural Guardrail: Automatically inject the current api path directory 
# into the runtime environment system paths to prevent relative lookup failures
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

# Expose the core modules to the absolute root level of the api package namespace
from .schemas import FrontendRidePayload
from .services import LatentGmmEngine, SupervisedPredictorPool

# Control the explicit public blueprint mapping of this package module
__all__ = ["FrontendRidePayload", "LatentGmmEngine", "SupervisedPredictorPool"]