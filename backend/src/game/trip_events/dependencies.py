"""The FastAPI dependencies methods for Jams."""

from http import HTTPStatus
from typing import Annotated, TypeAlias
from uuid import UUID

from core.users import GetUser
from fastapi import Depends, HTTPException, Query
from game.trip_events.models import TripEvent
from sqlalchemy import Result, Select, select
from sqlalchemy.exc import NoResultFound


async def get_trip_event(
    user: GetUser,
    uuid: Annotated[UUID, Query()],
) -> TripEvent:
    """Get a Trip Event."""
    statement: Select[TripEvent] = select(TripEvent).where(TripEvent.uuid == uuid)
    results: Result[TripEvent] = await user.session.execute(statement)

    try:
        trip_event: TripEvent = results.scalar_one()
    except NoResultFound as e:
        raise HTTPException(HTTPStatus.NOT_FOUND, 'Could not find TripEvent') from e

    # Load the parent Jam from the database
    await trip_event.awaitable_attrs.jam

    return trip_event


GetTripEvent: TypeAlias = Annotated[TripEvent, Depends(get_trip_event)]
