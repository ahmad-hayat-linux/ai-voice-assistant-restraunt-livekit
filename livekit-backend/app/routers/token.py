from datetime import timedelta
from uuid import uuid4

from fastapi import APIRouter
from livekit import api

from app.config import settings
from app.schemas import TokenOut

router = APIRouter(tags=["token"])


@router.post("/token", response_model=TokenOut)
def create_token():
    # The server picks the room, so a client can never join someone else's call.
    room = f"order-{uuid4().hex[:8]}"
    identity = f"customer-{uuid4().hex[:8]}"
    jwt = (
        api.AccessToken(settings.livekit_api_key, settings.livekit_api_secret)
        .with_identity(identity)
        .with_grants(api.VideoGrants(room_join=True, room=room))
        .with_ttl(timedelta(minutes=30))
        .to_jwt()
    )
    return TokenOut(token=jwt, url=settings.livekit_url, room=room)
