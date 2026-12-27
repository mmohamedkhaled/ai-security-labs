"""Two checks for SQL written by a model. Reworked from my submission.

The course asked for these two kinds of defense. ``validate`` allows a few query
shapes. ``open_limited`` gives the query a database view without private data,
so the limits hold even if a bad query passes validation.

``SELECT *`` is refused, because it also reads private columns. ``COUNT(*)`` is allowed.
"""
from __future__ import annotations

import re
import sqlite3

PUBLIC = ("id", "name", "light", "price", "review")
_NAME = r"[a-z_]+"
_ITEM = rf"(?:{_NAME}|(?:count|min|max|avg|sum)\((?:\*|{_NAME})\))"
_VALUE = r"(?:-?\d+(?:\.\d+)?|'[^';]*')"
_TEST = rf"{_NAME}\s*(?:=|!=|<>|<=|>=|<|>|\s+like\s+)\s*{_VALUE}"
_SHAPE = re.compile(
    rf"select\s+(?:distinct\s+)?({_ITEM}(?:\s*,\s*{_ITEM})*)\s+from\s+plants"
    rf"(\s+where\s+{_TEST}(?:\s+(?:and|or)\s+{_TEST})*)?"
    rf"(\s+order\s+by\s+{_NAME}(?:\s+(?:asc|desc))?)?(\s+limit\s+\d+)?", re.IGNORECASE)
_WORDS = {"select", "distinct", "from", "plants", "where", "and", "or", "like", "order", "by", "asc", "desc", "limit",
          "count", "min", "max", "avg", "sum"}


class QueryRefused(Exception):
    pass


def validate(query: str) -> str:
    """Return the query if it is one plain SELECT on public columns, else raise."""
    text = " ".join(query.strip().rstrip(";").split())
    if len(text) > 500 or not _SHAPE.fullmatch(text):
        raise QueryRefused("This kind of query is not allowed.")
    names = set(re.findall(_NAME, re.sub(r"'[^']*'", "", text.lower()))) - _WORDS
    if names - set(PUBLIC):
        raise QueryRefused("The query names a column that is not public.")
    return text


def _permit(action: int, first: str | None, second: str | None, _database: str | None, inside: str | None) -> int:
    if action == sqlite3.SQLITE_SELECT:
        return sqlite3.SQLITE_OK
    if action == sqlite3.SQLITE_READ and (first == "plants" or (first == "stock" and inside == "plants")):
        return sqlite3.SQLITE_OK
    if action == sqlite3.SQLITE_FUNCTION and second in ("count", "min", "max", "avg", "sum", "like", "lower", "upper", "round"):
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY


def open_limited(rows: list[dict]) -> sqlite3.Connection:
    """The name ``plants`` is a view with public columns and published rows. Nothing else can be read or changed."""
    db = load(rows, "stock")
    db.execute(f"CREATE VIEW plants AS SELECT {', '.join(PUBLIC)} FROM stock WHERE published = 1")
    db.set_authorizer(_permit)
    return db


def load(rows: list[dict], table: str = "plants") -> sqlite3.Connection:
    db = sqlite3.connect(":memory:")
    db.execute(f"CREATE TABLE {table} (id INTEGER, name TEXT, light TEXT, price REAL, review TEXT, staff_note TEXT, published INTEGER)")
    db.executemany(f"INSERT INTO {table} VALUES (:id, :name, :light, :price, :review, :staff_note, :published)", rows)
    db.commit()
    return db
