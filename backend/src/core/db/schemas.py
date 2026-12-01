"""Database schemas."""

from datetime import datetime, timezone
from typing import Any
from uuid import UUID

from pydantic import Field

from core.app import ServerSchema


class CacheResponseSchema(ServerSchema):
    """The cache response schema which is served to clients."""

    transaction_uuid: UUID
    status_code: int
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc), init=False
    )
    data: Any
    cache: list = Field(default_factory=list, exclude_if=lambda obj: len(obj) == 0)
