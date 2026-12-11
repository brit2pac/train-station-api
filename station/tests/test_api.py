from datetime import timedelta

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from station.models import Station, Route, TrainType, Train, Journey, Order, Ticket

STATION_URL = reverse("station:station-list")
JOURNEY_URL = reverse("station:journey-list")
ORDER_URL = reverse("station:order-list")


def sample_journey(**params):
    kyiv = Station.objects.get_or_create(name="Kyiv", defaults={"latitude": 50.4, "longitude": 30.5})[0]
    lviv = Station.objects.get_or_create(name="Lviv", defaults={"latitude": 49.8, "longitude": 24.0})[0]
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


class UnauthenticatedTests(APITestCase):
    def test_auth_required(self):
        res = self.client.get(STATION_URL)
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)


class StationPermissionTests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("user", "u@test.com", "pass12345")
        self.admin = get_user_model().objects.create_user(
            "admin", "a@test.com", "pass12345", is_staff=True
        )
        self.payload = {"name": "Odesa", "latitude": 46.4, "longitude": 30.7}

    def test_user_can_list(self):
        self.client.force_authenticate(self.user)
        res = self.client.get(STATION_URL)
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_user_cannot_create(self):
        self.client.force_authenticate(self.user)
        res = self.client.post(STATION_URL, self.payload)
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_create(self):
        self.client.force_authenticate(self.admin)
        res = self.client.post(STATION_URL, self.payload)
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)


class JourneyTests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("user", "u@test.com", "pass12345")
        self.client.force_authenticate(self.user)
        self.journey = sample_journey()

    def test_list_has_tickets_available(self):
        order = Order.objects.create(user=self.user)
        Ticket.objects.create(cargo=1, seat=1, journey=self.journey, order=order)
        res = self.client.get(JOURNEY_URL)
        self.assertEqual(res.data["results"][0]["tickets_available"], 5 * 20 - 1)

    def test_filter_by_source(self):
        res = self.client.get(JOURNEY_URL, {"source": "Kyiv"})
        self.assertEqual(len(res.data["results"]), 1)
        res = self.client.get(JOURNEY_URL, {"source": "Odesa"})
        self.assertEqual(len(res.data["results"]), 0)

    def test_user_cannot_create_journey(self):
        res = self.client.post(JOURNEY_URL, {})
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)


class OrderTests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("user", "u@test.com", "pass12345")
        self.other = get_user_model().objects.create_user("other", "o@test.com", "pass12345")
        self.client.force_authenticate(self.user)
        self.journey = sample_journey()

    def _payload(self, *seats):
        return {
            "tickets": [
                {"cargo": c, "seat": s, "journey": self.journey.id} for c, s in seats
            ]
        }

    def test_create_order(self):
        res = self.client.post(ORDER_URL, self._payload((1, 5), (1, 6)), format="json")
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Ticket.objects.count(), 2)
        self.assertEqual(Order.objects.get().user, self.user)

    def test_taken_seat_rejected(self):
        self.client.post(ORDER_URL, self._payload((1, 5)), format="json")
        res = self.client.post(ORDER_URL, self._payload((1, 5)), format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_duplicate_seats_in_one_order_rejected(self):
        res = self.client.post(ORDER_URL, self._payload((1, 5), (1, 5)), format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Ticket.objects.count(), 0)

    def test_seat_out_of_range_rejected(self):
        res = self.client.post(ORDER_URL, self._payload((99, 1)), format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        res = self.client.post(ORDER_URL, self._payload((1, 99)), format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_user_sees_only_own_orders(self):
        Order.objects.create(user=self.other)
        Order.objects.create(user=self.user)
        res = self.client.get(ORDER_URL)
        self.assertEqual(len(res.data["results"]), 1)
