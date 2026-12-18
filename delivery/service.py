from dataclasses import asdict
from typing import Any
from uuid import uuid4

from delivery.constants import (
    ACTIVE,
    CANCELLED,
    DISCOUNT_KM,
    DISCOUNT_PERCENT,
    VEHICLES,
)
from delivery.models import Order, OrderRequest
from delivery.repository import Repository
from delivery.validation import validate


def price_for(vehicle: str, km: int) -> int:
    price = VEHICLES[vehicle].rate * km
    return price * DISCOUNT_PERCENT // 100 if km >= DISCOUNT_KM else price


def overlaps(row: Order, request: OrderRequest) -> bool:
    return (
        row.status == ACTIVE
        and row.vehicle == request.vehicle
        and row.day == request.day
        and request.start < row.start + row.hours
        and row.start < request.start + request.hours
    )


class DeliveryService:
    def __init__(self, repository: Repository) -> None:
        self.repository = repository

    def create(self, data: dict[str, Any]) -> Order:
        request = validate(data)
        rows = self.repository.load()
        if any(overlaps(row, request) for row in rows):
            raise ValueError("Транспорт уже занят")
        order = Order(
            id=uuid4().hex,
            price=price_for(request.vehicle, request.km),
            status=ACTIVE,
            **asdict(request),
        )
        rows.append(order)
        self.repository.save(rows)
        return order

    def cancel(self, order_id: str) -> Order:
        rows = self.repository.load()
        for row in rows:
            if row.id == order_id:
                row.status = CANCELLED
                self.repository.save(rows)
                return row
        raise ValueError("Заказ не найден")
