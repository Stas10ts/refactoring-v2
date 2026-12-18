import json
import threading
from http.server import HTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest

import app
from delivery.constants import ACTIVE, CANCELLED
from delivery.models import Order, OrderRequest
from delivery.repository import Repository
from delivery.service import overlaps, price_for
from delivery.validation import validate
from delivery.web import make_handler


def order(**changes):
    base = dict(
        id="1",
        name="Alex",
        address="Абая 10",
        vehicle="Car",
        day="2027-01-01",
        start=10,
        hours=2,
        weight=1,
        km=5,
        price=1000,
        status=ACTIVE,
    )
    return Order(**(base | changes))


def request(**changes):
    base = dict(
        name="Alex",
        address="Абая 10",
        vehicle="Car",
        day="2027-01-01",
        start=11,
        hours=1,
        weight=1,
        km=5,
    )
    return OrderRequest(**(base | changes))


@pytest.mark.parametrize(
    "vehicle,km,price",
    [("Bike", 1, 100), ("Car", 19, 3800), ("Car", 20, 3600), ("Truck", 500, 270000)],
)
def test_price_for(vehicle, km, price):
    assert price_for(vehicle, km) == price


@pytest.mark.parametrize(
    "changes,expected",
    [
        ({"start": 12}, False),
        ({"start": 11}, True),
        ({"start": 9, "hours": 1}, False),
        ({"start": 9, "hours": 2}, True),
        ({"vehicle": "Van", "start": 11}, False),
        ({"day": "2027-01-02", "start": 11}, False),
    ],
)
def test_overlaps(changes, expected):
    assert overlaps(order(), request(**changes)) is expected


def test_cancelled_order_does_not_overlap():
    assert not overlaps(order(status=CANCELLED), request())


def test_validate_trims_text_and_returns_request():
    result = validate(
        dict(
            name=" Alex ",
            address=" Абая 10 ",
            vehicle="Bike",
            day="2027-01-01",
            start=8,
            hours=1,
            weight=1,
            km=1,
        )
    )
    assert result.name == "Alex"
    assert result.address == "Абая 10"


def test_validate_rejects_empty_payload():
    with pytest.raises(ValueError, match="имя"):
        validate({})


def test_repository_round_trip(tmp_path):
    repository = Repository(str(tmp_path / "x.json"))
    assert repository.load() == []
    repository.save([order()])
    assert repository.load() == [order()]


@pytest.fixture
def server(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "FILE", str(tmp_path / "orders.json"))
    handler = make_handler(
        app.load,
        {"/api/orders": app.create, "/api/cancel": lambda d: app.cancel(d.get("id"))},
    )
    httpd = HTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{httpd.server_port}"
    httpd.shutdown()
    httpd.server_close()


def post(url, data):
    req = Request(url, json.dumps(data).encode(), {"Content-Type": "application/json"})
    with urlopen(req, timeout=5) as response:
        return response.status, json.loads(response.read())


def test_http_create_list_cancel(server):
    data = dict(
        name="Alex",
        address="Абая 10",
        vehicle="Bike",
        day="2027-01-01",
        start=8,
        hours=1,
        weight=1,
        km=5,
    )
    status, created = post(server + "/api/orders", data)
    assert status == 201
    with urlopen(server + "/api/orders", timeout=5) as response:
        assert json.loads(response.read()) == [created]
    status, cancelled = post(server + "/api/cancel", {"id": created["id"]})
    assert (status, cancelled["status"]) == (200, "cancelled")


def test_http_errors(server):
    with pytest.raises(HTTPError) as bad:
        post(server + "/api/orders", {})
    assert bad.value.code == 400
    with pytest.raises(HTTPError) as missing:
        post(server + "/api/unknown", {})
    assert missing.value.code == 404
