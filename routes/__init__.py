from .campaigns import router as campaigns_router
from .adsets import router as adsets_router
from .webhooks import router as webhooks_router
from .agent import router as agent_router

__all__ = ["campaigns_router", "adsets_router", "webhooks_router", "agent_router"]
