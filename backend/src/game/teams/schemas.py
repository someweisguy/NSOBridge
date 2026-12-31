"""Pydantic Bout schemas."""

from uuid import UUID

from core.app import ClientSchema, ServerSchema
from game.participants.schemas import SkaterSchema


class TeamSchema(ServerSchema):
    """Represent a Team as a JSON schema."""

    uuid: UUID
    bout_uuid: UUID

    name: str
    league: str
    mnemonic: str
    bout_score: int
    jam_score: int
    timeouts_remaining: int
    reviews_remaining: int
    score_offset: int
    skaters: list[SkaterSchema]


class UpdateTeamSchema(ClientSchema):
    """Update a Team."""

    name: str | None = None
    league: str | None = None
    mnemonic: str | None = None
    timeouts_remaining: int | None = None
    reviews_remaining: int | None = None
    score_offset: int | None = None
