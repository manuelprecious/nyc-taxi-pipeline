# ml-service/api/services/transformers/__init__.py

# Map the base engineering class name using an alias to prevent package name clashes
from .pipeline_transformer import LatentGmmEngine as TaxiPipelineTransformer

# Expose the independent model feature slicing operations
from .duration_tf import extract_duration_features
from .revenue_tf import extract_revenue_features
from .efficiency_tf import extract_efficiency_features

# Expose the dependent stacked architecture feature operations
from .tip_presence_tf import extract_tip_presence_features
from .demand_tf import extract_demand_features
from .intensity_tf import extract_intensity_features

# Explicitly declare the public boundaries of the transformers package module
__all__ = [
    "TaxiPipelineTransformer",
    "extract_duration_features",
    "extract_revenue_features",
    "extract_efficiency_features",
    "extract_tip_presence_features",
    "extract_demand_features",
    "extract_intensity_features"
]