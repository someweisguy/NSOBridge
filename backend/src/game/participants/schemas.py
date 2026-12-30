"""Pydantic Skater schemas."""

from core.app import ServerSchema, register_model

from .models import Participant


@register_model(Participant)
class SkaterSchema(ServerSchema):
    """Represent a Skater as a JSON schema."""

    name: str
    num: str
