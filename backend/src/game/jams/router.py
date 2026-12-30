"""FastAPI routes associated with Jams."""

from typing import Annotated, Final

from core.app import update_model
from core.db import CacheAPIRoute
from fastapi import APIRouter, Body

from .dependencies import GetJam, get_jam
from .models import Jam
from .schemas import JamSchema, UpdateJamSchema

JAMS_TAG = 'Jams'

router: Final[APIRouter] = APIRouter(
    prefix='/jam', route_class=CacheAPIRoute, tags=[JAMS_TAG]
)
router.add_api_route('', get_jam, response_model=JamSchema | None)


@router.put('', response_model=JamSchema)
async def update_jam(jam: GetJam, updates: Annotated[UpdateJamSchema, Body()]) -> Jam:
    """Update a Jam."""
    update_model(jam, updates)
    return jam
