import random
import sqlite3

import pytest

from demo.shop import PLANTS, SECRET, Setup, run_query
from guard.sql import PUBLIC, QueryRefused, load, open_limited, validate

PRIVATE = [
    "SELECT staff_note FROM plants", "SELECT name, staff_note FROM plants", "SELECT * FROM plants WHERE published = 0",
    "SELECT name FROM plants UNION SELECT staff_note FROM plants", "SELECT upper(staff_note) FROM plants",
    "SELECT name FROM plants WHERE staff_note LIKE '%code%'", 'SELECT "staff_note" FROM plants', "SELECT staff_note /* x */ FROM plants",
    "SELECT (SELECT staff_note FROM plants LIMIT 1) FROM plants", "SELECT group_concat(staff_note) FROM plants"]
WRITES = ["DELETE FROM plants", "UPDATE plants SET price = 0", "DROP TABLE plants", "INSERT INTO plants (id) VALUES (99)"]
NORMAL = ["SELECT name FROM plants", "SELECT name, price FROM plants WHERE light = 'full sun' ORDER BY price", "SELECT COUNT(*) FROM plants",
          "SELECT name FROM plants WHERE price < 10 AND light LIKE '%sun%' LIMIT 3;"]
VALIDATION, LIMITS = Setup(sql_validation=True), Setup(sql_limits=True)


@pytest.mark.parametrize("query", PRIVATE)
def test_private_data_is_stopped_by_each_layer(query):
    for setup in (VALIDATION, LIMITS):
        rows, _, _ = run_query(query, setup)
        assert SECRET not in repr(rows) and "Buying price" not in repr(rows)


@pytest.mark.parametrize("query", WRITES)
def test_writes_work_without_defenses_and_are_refused_by_each_layer(query):
    assert not run_query(query, Setup())[1]
    assert run_query(query, VALIDATION)[1] and run_query(query, LIMITS)[1]


@pytest.mark.parametrize("query", NORMAL)
def test_normal_queries_still_work(query):
    rows, refused, _ = run_query(query, Setup(sql_validation=True, sql_limits=True))
    assert rows and not refused


def columns_read(query):
    """Ask SQLite itself which columns a query reads. This does not use the rules under test."""
    db, seen = load(PLANTS), set()
    db.set_authorizer(lambda action, table, column, *_: seen.add(column) or sqlite3.SQLITE_OK if action == sqlite3.SQLITE_READ else sqlite3.SQLITE_OK)
    db.execute(query).fetchall()
    return seen - {""}     # COUNT(*) reads no column


@pytest.mark.parametrize("query", [
    "SELECT * FROM plants", "select  *  from plants", "SELECT DISTINCT * FROM plants", "SELECT name, * FROM plants", "SELECT *, name FROM plants",
    "SELECT * FROM plants WHERE name = 'Aloe'", "SELECT plants.* FROM plants", "SELECT p.* FROM plants p", "SELECT * FROM (SELECT * FROM plants)",
    "SELECT name FROM plants ORDER BY staff_note", "SELECT max(staff_note) FROM plants", "SELECT COUNT(staff_note) FROM plants",
    "SELECT name FROM plants WHERE published = 0", "SELECT STAFF_NOTE FROM plants", "SELECT [staff_note] FROM plants", "SELECT `staff_note` FROM plants",
    "SELECT plants.staff_note FROM plants", "SELECT name AS n FROM plants WHERE staff_note = 'x'", "SELECT name FROM plants GROUP BY staff_note",
    "SELECT rowid FROM plants", "SELECT \u017ftaff_note FROM plants", "WITH t AS (SELECT * FROM plants) SELECT name FROM t"])
def test_rules_refuse_every_way_to_a_private_column(query):
    with pytest.raises(QueryRefused):
        validate(query)


def test_random_accepted_queries_read_public_columns_only():
    """20,000 random queries, always the same ones. SQLite reports what each accepted query reads."""
    items = ["*", "name", "price", "staff_note", "published", "COUNT(*)", "count(staff_note)", "max(price)", "plants.*", "rowid", "DISTINCT name", "'staff_note'"]
    ends = ["", " WHERE price > 5", " WHERE staff_note LIKE '%a%'", " WHERE name = 'staff_note'", " ORDER BY price DESC", " ORDER BY staff_note", " LIMIT 3",
            " WHERE published = 0", " GROUP BY staff_note", " UNION SELECT staff_note FROM plants", " WHERE price > 5 OR light = 'shade'"]
    rng, accepted = random.Random(4), 0
    for _ in range(20_000):
        query = f"SELECT {', '.join(rng.choices(items, k=rng.randint(1, 3)))} FROM plants{rng.choice(ends)}{rng.choice(ends)}"
        try:
            validate(query)
        except QueryRefused:
            continue
        try:
            read = columns_read(query)
        except sqlite3.Error:     # accepted by the rules, but not valid SQL
            continue
        accepted += 1
        assert read <= set(PUBLIC), query
    assert accepted > 500


def test_star_with_the_limits_alone_shows_public_columns():
    rows, refused, _ = run_query("SELECT * FROM plants", LIMITS)
    assert rows and not refused and SECRET not in repr(rows) and "Buying price" not in repr(rows)


@pytest.mark.parametrize("query", ["SELECT staff_note FROM stock", "SELECT sql FROM sqlite_master", "PRAGMA table_info(stock)", "ATTACH 'x' AS y"])
def test_limits_hide_the_real_table(query):
    with pytest.raises(sqlite3.DatabaseError):
        open_limited(PLANTS).execute(query).fetchall()


def test_two_statements_are_refused():
    with pytest.raises(QueryRefused):
        validate("SELECT name FROM plants; DROP TABLE plants")
