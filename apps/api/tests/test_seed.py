import pytest

from app.seed import parse_bool, parse_months


@pytest.mark.parametrize(
    ("value", "expected"),
    [("", []), ("3;1;3", [1, 3]), ("12; 6", [6, 12])],
)
def test_parse_months(value, expected):
    assert parse_months(value) == expected


def test_parse_months_rejects_out_of_range_values():
    with pytest.raises(ValueError, match="between 1 and 12"):
        parse_months("0;13")


@pytest.mark.parametrize(("value", "expected"), [("yes", True), ("TRUE", True), ("no", False), ("", False)])
def test_parse_bool(value, expected):
    assert parse_bool(value) is expected


def test_parse_bool_rejects_unrecognized_values():
    with pytest.raises(ValueError, match="Invalid boolean"):
        parse_bool("maybe")
