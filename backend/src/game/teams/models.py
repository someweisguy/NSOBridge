"""The Bout model and associated business logic."""

from __future__ import annotations

from typing import TYPE_CHECKING, Final, override
from uuid import UUID, uuid4

from core.db import CASCADE_CHILD, CASCADE_OTHER, BaseSQLModel
from game.participants.models import Participant
from game.timeouts.models import Timeout
from sqlalchemy import Constraint, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.orm.exc import DetachedInstanceError

if TYPE_CHECKING:
    from game.bouts.models import BaseBout

REQUIRED_NUM_TEAMS: Final[int] = 2
"""The minimum number of teams required to play a Bout."""


class Team(BaseSQLModel):
    """An abstract Team without any associated ruleset.

    A Team contains team-related information in a given Bout. Example information
    includes the number timeouts and official reviews remaining, as well as more obscure
    data like a team's score offset.
    """

    _bout_uuid: Mapped[UUID] = mapped_column(ForeignKey('bouts.uuid'), nullable=False)

    num: Mapped[int] = mapped_column(default=0)

    name: Mapped[str] = mapped_column()
    league: Mapped[str] = mapped_column(default='')
    mnemonic: Mapped[str] = mapped_column(default='')
    # TODO: Implement Team colors
    score_offset: Mapped[int] = mapped_column(default=0)
    timeouts_remaining: Mapped[int] = mapped_column(default=0)
    reviews_remaining: Mapped[int] = mapped_column(default=0)

    bout: Mapped[BaseBout] = relationship(
        back_populates='teams',
        cascade=CASCADE_OTHER,
        lazy='selectin',
        foreign_keys=[_bout_uuid],
    )
    skaters: Mapped[list[Participant]] = relationship(
        back_populates='team',
        cascade=CASCADE_CHILD,
        lazy='selectin',
        order_by=[Participant.num],
    )
    timeouts: Mapped[list[Timeout]] = relationship(
        back_populates='_team',
        cascade='all',  # Exclude `delete-orphan` as Timeouts can be called by officials
        lazy='selectin',
        order_by=[Timeout.num],
    )

    __tablename__: str = 'teams'
    __table_args__: tuple[Constraint, ...] = (UniqueConstraint('_bout_uuid', 'num'),)

    @classmethod
    def create(cls, name: str, num: int) -> Team:
        """Initialize a Team.

        Args:
            name (str): the name of this Team.
            num (int): the number of this Team.

        """
        team = Team(uuid=uuid4(), name=name, num=num)
        return team

    def __str__(self) -> str:
        """Get the string representation of this object.

        Returns:
            str: the string representation.

        """
        return f'team `{self.name}` in {self.bout}'

    @override
    def get_parents(self) -> tuple[BaseSQLModel, ...]:
        return (self.bout,) if self.bout is not None else ()

    @property
    def bout_score(self) -> int:
        """Calculate the total bout score of this Team.

        This method may change depending on the ruleset of the owning Bout.

        Returns:
            int: the total bout score of this Team.

        """
        bout_score: int = 0
        # FIXME: fix score calculation
        # try:  # TODO: remove try/except when calling undo/redo
        #     if self.bout is not None:
        #         for team_jam in self.team_jams:
        #             bout_score += self.bout.get_team_jam_score(team_jam)
        # except DetachedInstanceError:
        #     pass
        return bout_score

    @property
    def jam_score(self) -> int:
        """Calculate the current jam score of this Team.

        This method may change depending on the ruleset of the owning Bout.

        Returns:
            int: the current jam score of this Team.

        """
        jam_score: int = 0
        try:  # TODO: remove try/except when calling undo/redo
            if self.bout is None:
                return jam_score
            # FIXME: fix score calculation
            # for team_jam in reversed(self.team_jams):
            #     if team_jam.jam.is_started():
            #         break
            # jam_score = self.bout.get_team_jam_score(team_jam)
        except DetachedInstanceError:
            pass
        return jam_score
