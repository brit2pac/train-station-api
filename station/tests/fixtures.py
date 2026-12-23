from datetime import timedelta

from django.urls import reverse
from django.utils import timezone

from station.models import Station, Route, TrainType, Train, Journey

STATION_URL = reverse("station:station-list")
JOURNEY_URL = reverse("station:journey-list")
ORDER_URL = reverse("station:order-list")


def sample_journey(**params):
    kyiv = Station.objects.get_or_create(
        name="Kyiv", defaults={"latitude": 50.4, "longitude": 30.5}
    )[0]
    lviv = Station.objects.get_or_create(
        name="Lviv", defaults={"latitude": 49.8, "longitude": 24.0}
    )[0]
    route = Route.objects.create(source=kyiv, destination=lviv, distance=540)
    train_type = TrainType.objects.get_or_create(name="Intercity")[0]
    train = Train.objects.create(
        name="IC-1", cargo_num=5, places_in_cargo=20, train_type=train_type
    )
    now = timezone.now()
    defaults = {
        "route": route,
        "train": train,
        "departure_time": now + timedelta(days=1),
        "arrival_time": now + timedelta(days=1, hours=6),
    }
    defaults.update(params)
    return Journey.objects.create(**defaults)
