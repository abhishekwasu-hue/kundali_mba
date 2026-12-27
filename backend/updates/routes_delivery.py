"""webhooks (under /api/v1/webhooks/) and unsubscribe. Owner: agent C."""

from fastapi import APIRouter

router = APIRouter(prefix="/api/v1", tags=["updates"])
