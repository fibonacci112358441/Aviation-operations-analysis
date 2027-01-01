import pytest

from fetch_aircraft import (
    to_number,
    clean_text,
    transform_data
)


# Test numeric conversion
@pytest.mark.parametrize(
    "value, expected",
    [
        ("123.5", 123.5),
        (100, 100.0),
        (0, 0.0),
        (None, None),
        ("invalid", None),
        ("ground", None),
        ("NaN", None),
        ("inf", None),
        ("-inf", None),
    ]
)
def test_to_number(value, expected):
    assert to_number(value) == expected


# Test text cleaning
def test_clean_text():
    assert clean_text("  TEST123  ") == "TEST123"


# Create simulated aircraft data
def make_aircraft_data(**changes):

    aircraft = {
        "hex": "abc123",
        "flight": " TEST123 ",
        "r": "TEST-REG",
        "t": "B738",
        "lat": -33.9,
        "lon": 151.2,
        "alt_baro": 10000,
        "gs": 250,
        "track": 180,
        "baro_rate": 500
    }

    aircraft.update(changes)

    return {
        "now": 1798707205500,
        "ac": [aircraft]
    }


# Test valid aircraft data
def test_valid_aircraft():

    data = make_aircraft_data()

    rows = transform_data(data)

    assert len(rows) == 1
    assert rows[0][0] == "abc123"
    assert rows[0][1] == "TEST123"


# Test invalid coordinates
@pytest.mark.parametrize(
    "lat, lon",
    [
        (100, 151.2),
        (-100, 151.2),
        (-33.9, 200),
        (-33.9, -200),
        (None, 151.2),
        (-33.9, None),
    ]
)
def test_invalid_coordinates(lat, lon):

    data = make_aircraft_data(lat=lat, lon=lon)

    assert transform_data(data) == []


# Test invalid aircraft identifier
def test_invalid_aircraft_id():

    data = make_aircraft_data(hex="invalid")

    assert transform_data(data) == []


# Test aircraft on the ground
def test_ground_aircraft():

    data = make_aircraft_data(alt_baro="ground")

    rows = transform_data(data)

    assert len(rows) == 1
    assert rows[0][7] is None
    assert rows[0][11] is True