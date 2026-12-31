"""The Jam model and associated business logic."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any, override
from uuid import UUID  # noqa: TC003 - define for SQLAlchemy

from core.db import CASCADE_CHILD, CASCADE_OTHER, BaseSQLModel, CacheableSQLModel
from game.lineups.models import lineup_table
from game.models import AbstractOneShotModel
from sqlalchemy import (
    ForeignKey,
    Index,
    UniqueConstraint,
)
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from .types import StopReasonStr  # noqa: TC001 - Make SQLAlchemy happy

if TYPE_CHECKING:
    from datetime import datetime

    from game.bouts.models import BaseBout, Team
    from game.participants.models import Participant
    from game.trip_events.models import TripEvent


class Jam(AbstractOneShotModel, CacheableSQLModel):
    """An abstract Jam without any associated ruleset."""

    _bout_uuid: Mapped[UUID] = mapped_column(ForeignKey('bouts.uuid'))

    period: Mapped[int] = mapped_column()
    num: Mapped[int] = mapped_column()

    _stop_reason: Mapped[StopReasonStr | None] = mapped_column(default=None)

    bout: Mapped[BaseBout] = relationship(
        back_populates='jams',
        cascade=CASCADE_OTHER,
        lazy='selectin',
        foreign_keys=[_bout_uuid],
    )
    skaters: Mapped[list[Participant]] = relationship(
        back_populates='jams',
        lazy='selectin',
        secondary=lineup_table,
    )
    trip_events: Mapped[list[TripEvent]] = relationship(
        back_populates='jam',
        cascade=CASCADE_CHILD,
        lazy='selectin',
        overlaps='trip_events',
    )

    __tablename__: str = 'jams'
    __mapper_args__: dict[str, Any] = {
        'confirm_deleted_rows': False,
    }
    __table_args__: tuple = AbstractOneShotModel.__table_args__ + (
        UniqueConstraint('_bout_uuid', 'period', 'num'),
        Index('idx_jam_cache_key', '_bout_uuid', 'period', 'num'),
    )

    def __str__(self) -> str:
        """Return a str representation of this Jam.

        Returns:
            str: a str representation of this Jam.

        """
        return f'P{self.period + 1}-J{self.num + 1} in {self.bout}'

    @override
    def get_parents(self) -> tuple[BaseSQLModel, ...]:
        return (self.bout,)

    @property
    def stop_reason(self) -> StopReasonStr | None:
        """Get the reason that the Jam was stopped or None if it is ongoing.

        Returns:
            StopReasonStr | None: The Jam stop reason or None.

        """
        return self._stop_reason

    @stop_reason.setter
    def stop_reason(self, reason: StopReasonStr) -> None:
        if self.is_running():
            raise RuntimeError('Cannot set a stop reason if the Jam is still running')
        self._stop_reason = reason

    @hybrid_property
    def bout_uuid(self) -> UUID:
        """Get the UUID of parent Bout.

        Returns:
            UUID: the UUID of the Bout.

        """
        return self._bout_uuid

    def lead_is_declared(self) -> bool:
        """Return True if the lead Jammer has been declared.

        Returns:
            bool: True if lead is declared.

        """
        return any(event.lead for event in self.trip_events)

    @override
    def stop(self, timestamp: datetime) -> None:
        super().stop(timestamp)
        self.stop_reason = 'other'

    async def add_trip(self, team: Team, timestamp: datetime, passes: int) -> None:
        """Add a Jammer trip to the desired Team's TeamJam.

        Args:
            team (BaseTeam): the desired Team.
            timestamp (datetime): the timestamp at which to add the trip.
            passes (int): the number of passes the Jammer earned.

        """

    async def set_lead(self, team: Team, timestamp: datetime, lead: bool) -> None:
        """Set the lead Jammer status for the desired Team.

        Args:
            team (BaseTeam): the desired Team.
            timestamp (datetime): the timestamp at which to set lead.
            lead (bool): True if the Jammer has been declared lead.

        """

    async def set_lost(self, team: Team, timestamp: datetime, lost: bool) -> None:
        """Set the lead eligibility for the desired Team.

        Args:
            team (BaseTeam): the desired Team.
            timestamp (datetime): the timestamp at which to set lead eligibility.
            lost (bool): True if the Jammer has lost lead eligibility.

        """

    async def set_star_pass(
        self, team: Team, timestamp: datetime, star_pass: bool
    ) -> None:
        """Add a star pass to the desired Team.

        Args:
            team (BaseTeam): the desired Team.
            timestamp (datetime): the timestamp at which to add the star pass.
            star_pass (bool): True if the star has been successfully passed.

        """
