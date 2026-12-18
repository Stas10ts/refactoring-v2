from datetime import date
from typing import Any

from delivery.constants import CLOSE, OPEN, VEHICLES
from delivery.models import OrderRequest


def _text(data: dict[str, Any], key: str, message: str) -> str:
    value = data.get(key, "")
    if not isinstance(value, str) or not value.strip():
        raise ValueError(message)
    return value.strip()


def _check_day(day: Any) -> None:
    try:
        date.fromisoformat(day)
    except (ValueError, TypeError) as exc:
        raise ValueError("Некорректная дата") from exc


def _check_window(start: int, hours: int) -> None:
    if start < OPEN or hours < 1 or start + hours > CLOSE:
        raise ValueError("Время вне рабочего дня")


def _check_load(vehicle: str, weight: int, km: int) -> None:
    if vehicle not in VEHICLES:
        raise ValueError("Неизвестный транспорт")
    if not 1 <= weight <= VEHICLES[vehicle].max_weight:
        raise ValueError("Недопустимый вес груза")
    if not 1 <= km <= VEHICLES[vehicle].max_km:
        raise ValueError("Недопустимое расстояние")


def validate(data: dict[str, Any]) -> OrderRequest:
    name = _text(data, "name", "Укажите имя")
    address = _text(data, "address", "Укажите адрес")
    vehicle = data.get("vehicle")
    day = data.get("day")
    start, hours = data.get("start"), data.get("hours")
    weight, km = data.get("weight"), data.get("km")
    _check_day(day)
    if any(type(x) is not int for x in (start, hours, weight, km)):
        raise ValueError("Введите целые числа")
    _check_window(start, hours)
    _check_load(vehicle, weight, km)
    return OrderRequest(name, address, vehicle, day, start, hours, weight, km)
