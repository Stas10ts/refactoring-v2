import pytest

import app


@pytest.fixture(autouse=True)
def storage(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "FILE", str(tmp_path / "orders.json"))


def payload(**changes):
    return (
        dict(
            name="Alex",
            address="Абая 10",
            vehicle="Bike",
            day="2027-01-01",
            start=8,
            hours=1,
            weight=1,
            km=5,
        )
        | changes
    )


@pytest.mark.parametrize(
    "vehicle,price", [("Bike", 500), ("Car", 1000), ("Van", 1750), ("Truck", 3000)]
)
def test_rates(vehicle, price):
    assert app.create(payload(vehicle=vehicle))["price"] == price


@pytest.mark.parametrize("km,price", [(19, 1900), (20, 1800), (30, 2700)])
def test_discount(km, price):
    assert app.create(payload(km=km))["price"] == price


@pytest.mark.parametrize(
    "vehicle,weight,km",
    [
        ("Bike", 5, 30),
        ("Car", 30, 100),
        ("Van", 300, 300),
        ("Truck", 1500, 500),
    ],
)
def test_upper_limits_are_allowed(vehicle, weight, km):
    row = app.create(payload(vehicle=vehicle, weight=weight, km=km))
    assert row["status"] == "active"


@pytest.mark.parametrize(
    "changes",
    [
        {"hours": 0},
        {"start": 7},
        {"start": 20},
        {"start": 19, "hours": 2},
        {"weight": 6},
        {"weight": 0},
        {"km": 0},
        {"km": 31},
        {"vehicle": "Car", "weight": 31},
        {"vehicle": "Truck", "km": 501},
        {"name": " "},
        {"address": ""},
        {"vehicle": "Plane"},
        {"day": "bad"},
        {"hours": True},
        {"km": "5"},
    ],
)
def test_invalid(changes):
    with pytest.raises(ValueError):
        app.create(payload(**changes))


def test_overlap():
    app.create(payload(hours=2))
    with pytest.raises(ValueError, match="занят"):
        app.create(payload(start=9))
    assert app.create(payload(start=10))["start"] == 10


def test_other_vehicle_and_day_do_not_conflict():
    app.create(payload(hours=2))
    assert app.create(payload(vehicle="Car"))["vehicle"] == "Car"
    assert app.create(payload(day="2027-01-02"))["day"] == "2027-01-02"


def test_cancel_frees_the_slot():
    row = app.create(payload())
    assert app.cancel(row["id"])["status"] == "cancelled"
    assert app.create(payload())["status"] == "active"


def test_storage():
    row = app.create(payload(name="  Alex  "))
    assert row["name"] == "Alex"
    assert app.load() == [row]


def test_unknown_cancel():
    with pytest.raises(ValueError):
        app.cancel("missing")
