from delivery.models import Vehicle

VEHICLES = {
    "Bike": Vehicle(rate=100, max_weight=5, max_km=30),
    "Car": Vehicle(rate=200, max_weight=30, max_km=100),
    "Van": Vehicle(rate=350, max_weight=300, max_km=300),
    "Truck": Vehicle(rate=600, max_weight=1500, max_km=500),
}
OPEN = 8
CLOSE = 20
DISCOUNT_KM = 20
DISCOUNT_PERCENT = 90
ACTIVE = "active"
CANCELLED = "cancelled"
