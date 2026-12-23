from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from station.models import Ticket, Order
from station.tests.fixtures import ORDER_URL, sample_journey


class OrderTests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            "user", "u@test.com", "pass12345"
        )
        self.other = get_user_model().objects.create_user(
            "other", "o@test.com", "pass12345"
        )
        self.client.force_authenticate(self.user)
        self.journey = sample_journey()

    def _payload(self, *seats):
        return {
            "tickets": [
                {"cargo": c, "seat": s, "journey": self.journey.id}
                for c, s in seats
            ]
        }

    def test_create_order(self):
        res = self.client.post(
            ORDER_URL, self._payload((1, 5), (1, 6)), format="json"
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Ticket.objects.count(), 2)
        self.assertEqual(Order.objects.get().user, self.user)

    def test_taken_seat_rejected(self):
        self.client.post(ORDER_URL, self._payload((1, 5)), format="json")
        res = self.client.post(ORDER_URL, self._payload((1, 5)), format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_duplicate_seats_in_one_order_rejected(self):
        res = self.client.post(
            ORDER_URL, self._payload((1, 5), (1, 5)), format="json"
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Ticket.objects.count(), 0)

    def test_seat_out_of_range_rejected(self):
        res = self.client.post(
            ORDER_URL, self._payload((99, 1)), format="json"
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        res = self.client.post(
            ORDER_URL, self._payload((1, 99)), format="json"
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_user_sees_only_own_orders(self):
        Order.objects.create(user=self.other)
        Order.objects.create(user=self.user)
        res = self.client.get(ORDER_URL)
        self.assertEqual(len(res.data["results"]), 1)

    def test_write_conflict_rolls_back_order(self):
        for error in (
            IntegrityError("duplicate seat"),
            ValidationError("duplicate seat"),
        ):
            with self.subTest(error=type(error).__name__):
                with patch(
                    "station.serializers.Ticket.objects.create",
                    side_effect=error,
                ):
                    response = self.client.post(
                        ORDER_URL, self._payload((1, 5)), format="json"
                    )
                self.assertEqual(
                    response.status_code, status.HTTP_400_BAD_REQUEST
                )
                self.assertEqual(Order.objects.count(), 0)
                self.assertEqual(Ticket.objects.count(), 0)
