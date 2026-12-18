from dataclasses import dataclass


@dataclass(frozen=True)
class Vehicle:
    rate: int
    max_weight: int
    max_km: int


@dataclass(frozen=True)
class OrderRequest:
    name: str
    address: str
    vehicle: str
    day: str
    start: int
    hours: int
    weight: int
    km: int


@dataclass
class Order:
    id: str
    name: str
    address: str
    vehicle: str
    day: str
    start: int
    hours: int
    weight: int
    km: int
    price: int
    status: str
