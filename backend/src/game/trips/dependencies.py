"""The FastAPI dependencies methods for Jams."""

from http import HTTPStatus
from typing import Annotated, TypeAlias
from uuid import UUID

from core.users import GetUser
from fastapi import Depends, HTTPException, Query
from game.trips.models import Trip
from sqlalchemy import Result, Select, select
from sqlalchemy.exc import NoResultFound


async def get_trip_event(
    user: GetUser,
    uuid: Annotated[UUID, Query()],
) -> Trip:
    """Get a Trip Event."""
    statement: Select[Trip] = select(Trip).where(Trip.uuid == uuid)
    results: Result[Trip] = await user.session.execute(statement)

    try:
        trip_event: Trip = results.scalar_one()
    except NoResultFound as e:
        raise HTTPException(HTTPStatus.NOT_FOUND, 'Could not find TripEvent') from e

    # Load the parent Jam from the database
    await trip_event.awaitable_attrs.jam

    return trip_event


GetTripEvent: TypeAlias = Annotated[Trip, Depends(get_trip_event)]
