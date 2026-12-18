"""Room rules: the pure checks applied to a create-room body before it reaches the database."""

import pytest

from roombooker.rooms import RoomInputError, clean_room

NAME_REQUIRED = "Room name is required."
NAME_TOO_LONG = "Room name must be at most 100 characters."
CAPACITY_RANGE = "Capacity must be a whole number from 1 to 1000."


# 11. name is trimmed; name_key is the trimmed name Unicode case-folded (BR1.3)
@pytest.mark.parametrize(
    "raw_name, name, name_key",
    [
        ("ATLAS", "ATLAS", "atlas"),
        (" atlas ", "atlas", "atlas"),
        ("  Board Room\t", "Board Room", "board room"),
        ("Straße", "Straße", "strasse"),
    ],
)
def test_name_is_trimmed_and_name_key_is_case_folded(raw_name, name, name_key):
    assert clean_room({"name": raw_name, "capacity": 8}) == (name, name_key, 8)


def test_names_equal_ignoring_case_share_a_name_key():
    _, upper_key, _ = clean_room({"name": "Ärzte", "capacity": 8})
    _, lower_key, _ = clean_room({"name": "ärzte", "capacity": 8})
    assert upper_key == lower_key


# 12. missing, non-text or empty-after-trim name -> "Room name is required." (BR1.1)
@pytest.mark.parametrize(
    "body",
    [
        {"capacity": 8},
        {"name": None, "capacity": 8},
        {"name": 42, "capacity": 8},
        {"name": ["Atlas"], "capacity": 8},
        {"name": "", "capacity": 8},
        {"name": "    ", "capacity": 8},
    ],
)
def test_missing_or_blank_name_is_refused(body):
    with pytest.raises(RoomInputError) as error:
        clean_room(body)
    assert error.value.message == NAME_REQUIRED


# 13. name over 100 characters -> "Room name must be at most 100 characters." (S1.1)
def test_name_over_100_characters_is_refused():
    with pytest.raises(RoomInputError) as error:
        clean_room({"name": "a" * 101, "capacity": 8})
    assert error.value.message == NAME_TOO_LONG


def test_name_of_100_unicode_characters_after_trimming_is_accepted():
    name = "é" * 100
    assert clean_room({"name": f"  {name}  ", "capacity": 8})[0] == name


# 14. capacity true, 2.5, "8", 0, 1001, missing -> range message (BR1.2, S1.2)
@pytest.mark.parametrize(
    "body",
    [
        {"name": "Atlas", "capacity": True},
        {"name": "Atlas", "capacity": False},
        {"name": "Atlas", "capacity": 2.5},
        {"name": "Atlas", "capacity": "8"},
        {"name": "Atlas", "capacity": 0},
        {"name": "Atlas", "capacity": -1},
        {"name": "Atlas", "capacity": 1001},
        {"name": "Atlas", "capacity": None},
        {"name": "Atlas"},
    ],
)
def test_capacity_outside_whole_1_to_1000_is_refused(body):
    with pytest.raises(RoomInputError) as error:
        clean_room(body)
    assert error.value.message == CAPACITY_RANGE


@pytest.mark.parametrize("capacity", [1, 1000])
def test_capacity_limits_are_accepted(capacity):
    assert clean_room({"name": "Atlas", "capacity": capacity})[2] == capacity
