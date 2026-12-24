"""The Roster and Skater model and associated business logic."""

from __future__ import annotations

from typing import TYPE_CHECKING, override
from uuid import UUID  # noqa: TC003

from core.db import CASCADE_OTHER, BaseSQLModel, CacheableSQLModel
from sqlalchemy import Column, Constraint, ForeignKey, Table, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from game.bouts.models import Team
    from game.jams.models import Jam
    from sqlalchemy.sql.base import ReadOnlyColumnCollection


lineup_table: Table[ReadOnlyColumnCollection[str, Column[UUID]]] = Table(
    'lineups',
    BaseSQLModel.metadata,
    Column('_jam_uuid', ForeignKey('jams.uuid'), primary_key=True),
    Column('_skater_uuid', ForeignKey('skaters.uuid'), primary_key=True),
)
"""An association table which allows a many-to-many relationship between Skaters and 
Jams."""


class Skater(CacheableSQLModel):
    """Represent a singular Skater in roller derby."""

    _team_uuid: Mapped[UUID] = mapped_column(ForeignKey('teams.uuid'))
    _person_uuid: Mapped[UUID | None] = mapped_column(
        # ForeignKey('people.uuid'),  # TODO: Add `people` table
        default=None
    )

    num: Mapped[str] = mapped_column()
    name: Mapped[str] = mapped_column()
    is_captain: Mapped[bool] = mapped_column(default=False)
    is_skating: Mapped[bool] = mapped_column(default=True)
    pronouns: Mapped[str] = mapped_column(default='')

    # TODO: add Person relationship
    team: Mapped[Team] = relationship(
        cascade=CASCADE_OTHER,
        lazy='selectin',
        foreign_keys=[_team_uuid],
    )
    jams: Mapped[list[Jam]] = relationship(
        back_populates='skaters',
        lazy='selectin',
        secondary=lineup_table,
    )

    __tablename__: str = 'skaters'
    __table_args__: tuple[Constraint, ...] = (UniqueConstraint('_team_uuid', 'num'),)

    def __init__(self, name: str, number: str) -> None:
        """Initialize a Skater.

        Args:
            name (str): The roller derby name of this Skater. This should be the name
            which the Skater skates as, which is frequently not the Skater's legal name.
            number (str): The number of this skater. This value is represented
            as a `str` because Skater number are allowed to include alphanumeric
            characters and because numbers with leading zeroes should be considered
            distinct from numbers without leading zeroes, e.g. `007 != 7`.

        """
        super().__init__(name=name, number=str(number))

    @override
    def get_parents(self) -> tuple[BaseSQLModel, ...]:
        return (self.team,)
