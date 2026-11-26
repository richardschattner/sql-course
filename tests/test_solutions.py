"""Every reference solution must pass its own check, and the checker must reject wrong answers."""

import pytest

from course.solutions import EXERCISES
from course.testing import grade, solution_sql


@pytest.fixture(scope="session", autouse=True)
def _db():
    from course.db import ensure_db

    ensure_db()


@pytest.mark.parametrize("ex_id", sorted(EXERCISES, key=lambda s: [int(p) for p in s.split(".")]))
def test_solution_passes(ex_id):
    status, message = grade(ex_id, solution_sql(ex_id))
    assert status == "pass", f"{ex_id}: {message}"


@pytest.mark.parametrize("ex_id", sorted(EXERCISES, key=lambda s: [int(p) for p in s.split(".")]))
def test_blank_stub_is_todo(ex_id):
    assert grade(ex_id, "-- your SQL here")[0] == "todo"


def test_wrong_answers_are_rejected():
    assert grade("1.3", "SELECT 1")[0] == "fail"  # right shape, wrong value
    assert grade("1.1", "SELECT id FROM categories")[0] == "fail"  # wrong number of columns
    assert grade("1.1", "SELECT * FROM nope")[0] == "fail"  # SQL error is reported, not raised
    assert grade("1.1", "SELEC *")[0] == "fail"
    assert grade("1.2", "SELECT name AS n, price FROM products")[0] == "fail"  # columns=True


def test_extra_and_missing_rows_have_helpful_messages():
    _, msg = grade("1.4", "SELECT id, customer_id, order_date FROM orders LIMIT 3")
    assert "Expected 500" in msg and "returned 3" in msg
