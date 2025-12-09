from .start import router as start_router
from .analytics import router as analytics_router
from .nutrition import router as nutrition_router
from .training import router as training_router

__all__ = [
    'start_router',
    'analytics_router',
    'nutrition_router',
    'training_router'
]
