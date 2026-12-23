from datetime import timedelta

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from station.models import Ticket, Order
from station.tests.fixtures import JOURNEY_URL, sample_journey


class JourneyTests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            "user", "u@test.com", "pass12345"
        )
        self.client.force_authenticate(self.user)
        self.journey = sample_journey()

    def test_list_has_tickets_available(self):
        order = Order.objects.create(user=self.user)
        Ticket.objects.create(
            cargo=1, seat=1, journey=self.journey, order=order
        )
        res = self.client.get(JOURNEY_URL)
        self.assertEqual(
            res.data["results"][0]["tickets_available"], 5 * 20 - 1
        )

    def test_filter_by_source(self):
        res = self.client.get(JOURNEY_URL, {"source": "Kyiv"})
        self.assertEqual(len(res.data["results"]), 1)
        res = self.client.get(JOURNEY_URL, {"source": "Odesa"})
        self.assertEqual(len(res.data["results"]), 0)

    def test_user_cannot_create_journey(self):
        res = self.client.post(JOURNEY_URL, {})
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_invalid_date_returns_400(self):
        response = self.client.get(JOURNEY_URL, {"date": "abc"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("date", response.data)

    def test_date_filter_matches_departure(self):
        date = self.journey.departure_time.date().isoformat()
        response = self.client.get(JOURNEY_URL, {"date": date})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_patch_one_time_uses_existing_other_time(self):
        staff = get_user_model().objects.create(
            username="staff", is_staff=True
        )
        self.client.force_authenticate(staff)
        url = reverse("station:journey-detail", args=[self.journey.pk])
        departure = self.journey.departure_time + timedelta(minutes=10)
        response = self.client.patch(
            url, {"departure_time": departure.isoformat()}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.journey.refresh_from_db()
        self.assertEqual(self.journey.departure_time, departure)
        arrival = departure - timedelta(minutes=1)
        response = self.client.patch(
            url, {"arrival_time": arrival.isoformat()}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_sold_ticket_prevents_deleting_journey_and_dependencies(self):
        order = Order.objects.create(user=self.user)
        Ticket.objects.create(
            cargo=1, seat=1, journey=self.journey, order=order
        )
        staff = get_user_model().objects.create(
            username="staff", is_staff=True
        )
        self.client.force_authenticate(staff)
        for name, pk in [
            ("station:journey-detail", self.journey.pk),
            ("station:route-detail", self.journey.route_id),
            ("station:train-detail", self.journey.train_id),
        ]:
            with self.subTest(name=name):
                response = self.client.delete(reverse(name, args=[pk]))
                self.assertEqual(
                    response.status_code, status.HTTP_409_CONFLICT
                )
        self.assertEqual(Ticket.objects.count(), 1)
