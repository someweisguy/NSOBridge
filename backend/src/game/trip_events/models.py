"""Trip Event database model."""

from datetime import datetime
from typing import override
from uuid import UUID, uuid4

from core.db import CASCADE_OTHER, BaseSQLModel
from game import BaseBout, Team
from game.jams.models import Jam
from sqlalchemy import CheckConstraint, Constraint, ForeignKey, ForeignKeyConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship


class TripEvent(BaseSQLModel):
    """Represent a TripEvent in a TeamJam.

    A TripEvent represents an event that takes place during a jammer's Trip in a Jam. It
    should be noticed that there is a subtle distinction between a trip and a TripEvent.
    In the WFTDA 2025 ruleset, a trip is when a jammer gains position ahead of the pack.
    A TripEvent is any remarkable event that may occur during a trip, including the
    completion of the trip.

    Events that may occur during a trip include completing a star pass or losing lead
    eligibility.
    """

    _bout_uuid: Mapped[UUID | None] = mapped_column(
        ForeignKey('bouts.uuid'), nullable=False
    )
    _jam_uuid: Mapped[UUID | None] = mapped_column(nullable=False)
    _team_uuid: Mapped[UUID | None] = mapped_column(nullable=False)

    timestamp: Mapped[datetime] = mapped_column()
    lead: Mapped[bool] = mapped_column(default=False)
    lost: Mapped[bool] = mapped_column(default=False)
    passes: Mapped[int | None] = mapped_column(default=None)
    star_pass: Mapped[bool] = mapped_column(default=False)

    bout: Mapped[BaseBout] = relationship(
        back_populates='trip_events',
        cascade=CASCADE_OTHER,
        lazy='selectin',
        foreign_keys=[_bout_uuid],
        overlaps='trip_events',
    )
    jam: Mapped[Jam] = relationship(
        # TODO: back_populates='trip_events',
        cascade=CASCADE_OTHER,
        lazy='selectin',
        foreign_keys=[_jam_uuid],
        overlaps='trip_events',
    )
    team: Mapped[Team] = relationship(
        # TODO: back_populates='trip_events',
        cascade=CASCADE_OTHER,
        lazy='selectin',
        foreign_keys=[_team_uuid],
    )

    __tablename__: str = 'trip_events'
    __table_args__: tuple[Constraint, ...] = (
        # Use two composite foreign keys to ensure Bout and Jam come from the same Bout
        ForeignKeyConstraint(
            ['_bout_uuid', '_jam_uuid'], ['jams._bout_uuid', 'jams.uuid']
        ),
        ForeignKeyConstraint(
            ['_bout_uuid', '_team_uuid'], ['teams._bout_uuid', 'teams.uuid']
        ),
        # Ensures that the record contains data
        CheckConstraint('passes = 0 OR (lead = 0 AND lost = 0 AND star_pass = 0)'),
    )

    @classmethod
    def create(
        cls,
        timestamp: datetime,
        *,
        lead: bool = False,
        lost: bool = False,
        passes: int | None = None,
        star_pass: bool = False,
    ):
        """Initialize a Trip.

        Args:
            timestamp (datetime): the timestamp of the TripEvent.
            lead (bool, optional): True if lead was assessed after this TripEvent.
            Defaults to False.
            lost (bool, optional): True if lead eligibility was lost after this
            TripEvent. Defaults to False.
            passes (int | None, optional): the number of legal passes that were earned
            during this TripEvent. Setting this value to an integer is interpreted as a
            complete trip. If a trip has not been completed, this value should be set to
            None. Defaults to None.
            star_pass (bool, optional): True if a legal star pass was completed after
            this TripEvent. Defaults to False.

        """
        return TripEvent(
            team_jam=None,
            uuid=uuid4(),  # Required when adding a new Trip
            timestamp=timestamp,
            lead=lead,
            lost=lost,
            passes=passes,
            star_pass=star_pass,
        )

    @override
    def get_parents(self) -> tuple[BaseSQLModel, ...]:
        return tuple(
            parent for parent in (self.bout, self.jam, self.team) if parent is not None
        )

    def is_empty(self) -> bool:
        """Return True if this TripEvent is empty.

        A TripEvent is empty if it does not contain any meaningful data. Typically an
        empty TripEvent should be pruned from the database.

        Returns:
            bool: if the TripEvent is empty.

        """
        return self.passes is None and not any([self.lead, self.lost, self.star_pass])
