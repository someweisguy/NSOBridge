"""Pydantic Trip Event schemas."""

from datetime import datetime
from uuid import UUID

from core.app import ClientSchema, ServerSchema


class UpdateTripEventSchema(ClientSchema):
    """The updatable fields in a TripEvent."""

    timestamp: datetime | None = None
    lead: bool | None = None
    lost: bool | None = None
    passes: int | None = None
    star_pass: bool | None = None


class TripEventSchema(ServerSchema):
    """Represent a TripEvent as a JSON schema."""

    uuid: UUID

    timestamp: datetime
    lead: bool
    lost: bool
    passes: int | None
    star_pass: bool
