"""Pydantic Jam schemas."""

from datetime import datetime
from uuid import UUID

from core.app import ClientSchema, ServerSchema, register_model

from .models import Jam
from .types import StopReasonStr


class UpdateJamSchema(ClientSchema):
    """The updatable fields in a Jam."""

    stop_reason: StopReasonStr | None = None


@register_model(Jam)
class JamSchema(ServerSchema):
    """Represent a Jam as a JSON schema."""

    uuid: UUID

    bout_uuid: UUID
    period: int
    num: int

    start_timestamp: datetime | None
    stop_timestamp: datetime | None
    stop_reason: StopReasonStr | None
