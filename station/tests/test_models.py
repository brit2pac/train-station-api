from datetime import timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase

from station.models import Ticket
from station.tests.fixtures import sample_journey


class ModelValidationTests(TestCase):
    def test_journey_rejects_arrival_before_departure(self):
        journey = sample_journey()
        journey.arrival_time = journey.departure_time - timedelta(minutes=1)
        with self.assertRaises(ValidationError):
            journey.clean()

    def test_ticket_rejects_seats_outside_train_capacity(self):
        journey = sample_journey()
        for cargo, seat in [(0, 1), (6, 1), (1, 0), (1, 21)]:
            with self.subTest(cargo=cargo, seat=seat):
                with self.assertRaises(ValidationError):
                    Ticket(journey=journey, cargo=cargo, seat=seat).clean()
