import os
from dataclasses import asdict
from typing import Any

from delivery.repository import Repository
from delivery.service import DeliveryService

FILE = os.environ.get("ORDERS_FILE", "orders.json")


def create(data: dict[str, Any]) -> dict[str, Any]:
    return asdict(DeliveryService(Repository(FILE)).create(data))


def cancel(order_id: str) -> dict[str, Any]:
    return asdict(DeliveryService(Repository(FILE)).cancel(order_id))


def load() -> list[dict[str, Any]]:
    return [asdict(row) for row in Repository(FILE).load()]


def main() -> None:
    from vercel_app import app

    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "8000")))


if __name__ == "__main__":
    import sys

    sys.modules["app"] = sys.modules[__name__]
    main()
