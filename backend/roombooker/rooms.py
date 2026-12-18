"""Room rules (BR1.1, BR1.2, BR1.3, S1.1, S1.2): pure checks, no database, no framework."""

NAME_MAX_LENGTH = 100
CAPACITY_MIN = 1
CAPACITY_MAX = 1000

NAME_REQUIRED = "Room name is required."
NAME_TOO_LONG = f"Room name must be at most {NAME_MAX_LENGTH} characters."
CAPACITY_RANGE = f"Capacity must be a whole number from {CAPACITY_MIN} to {CAPACITY_MAX}."


class RoomInputError(ValueError):
    """A create-room body breaks a room rule; message is the plain English detail."""

    def __init__(self, message):
        super().__init__(message)
        self.message = message


def name_key(name):
    """The key two names share when they are equal ignoring case: trimmed, Unicode case-folded."""
    return name.strip().casefold()


def _clean_name(value):
    if not isinstance(value, str) or not value.strip():
        raise RoomInputError(NAME_REQUIRED)
    name = value.strip()
    if len(name) > NAME_MAX_LENGTH:
        raise RoomInputError(NAME_TOO_LONG)
    return name


def _clean_capacity(value):
    # bool is a subclass of int in Python, but true/false are not capacities.
    is_whole_number = isinstance(value, int) and not isinstance(value, bool)
    if not is_whole_number or not CAPACITY_MIN <= value <= CAPACITY_MAX:
        raise RoomInputError(CAPACITY_RANGE)
    return value


def clean_room(body):
    """Check a create-room body (a dict) and return (name, name_key, capacity)."""
    name = _clean_name(body.get("name"))
    capacity = _clean_capacity(body.get("capacity"))
    return name, name_key(name), capacity
