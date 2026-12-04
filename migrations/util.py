"""Helpers for idempotent Alembic upgrades (e.g. after init_db)."""

from alembic import op
from sqlalchemy import inspect


def _insp():
    return inspect(op.get_bind())


def table_exists(name: str) -> bool:
    return name in _insp().get_table_names()


def column_exists(table: str, column: str) -> bool:
    return column in {c["name"] for c in _insp().get_columns(table)}


def unique_constraint_exists(table: str, name: str) -> bool:
    for uc in _insp().get_unique_constraints(table):
        if uc.get("name") == name:
            return True
    return False