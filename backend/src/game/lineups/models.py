"""SQLAlchemy models for Lineups."""

from uuid import UUID

from core.db import BaseSQLModel
from sqlalchemy import Column, ForeignKeyConstraint, Table
from sqlalchemy.sql.base import ReadOnlyColumnCollection

lineup_table: Table[ReadOnlyColumnCollection[str, Column[UUID]]] = Table(
    'lineups',
    BaseSQLModel.metadata,
    Column('_bout_uuid', primary_key=True),
    Column('_jam_uuid', primary_key=True),
    Column('_participant_uuid', primary_key=True),
    ForeignKeyConstraint(['_bout_uuid', '_jam_uuid'], ['jams._bout_uuid', 'jams.uuid']),
    ForeignKeyConstraint(
        ['_bout_uuid', '_participant_uuid'],
        ['participants._bout_uuid', 'participants.uuid'],
    ),
)
"""An association table which allows a many-to-many relationship between Skaters and 
Jams."""
