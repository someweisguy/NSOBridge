"""FastAPI routes associated with Jams."""

from typing import Annotated, Final

from core.app import update_model
from core.db import CacheAPIRoute
from fastapi import APIRouter, Body

from .dependencies import GetTripEvent
from .schemas import UpdateTripEventSchema

JAMS_TAG = 'Jams'

router: Final[APIRouter] = APIRouter(
    prefix='/jam', route_class=CacheAPIRoute, tags=[JAMS_TAG]
)


@router.put('/tripEvent')
async def update_trip(
    trip_event: GetTripEvent, updates: Annotated[UpdateTripEventSchema, Body()]
):
    """Update a Trip Event."""
    update_model(trip_event, updates)
    # FIXME: handle trip updating


@router.delete('/tripEvent')
async def delete_trip_event(
    trip_event: GetTripEvent,
):
    """Delete a Trip Event."""
    # FIXME: handle trip deletion
    del trip_event
