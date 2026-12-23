from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from station.tests.fixtures import STATION_URL


class UnauthenticatedTests(APITestCase):
    def test_auth_required(self):
        res = self.client.get(STATION_URL)
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)


class StationPermissionTests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            "user", "u@test.com", "pass12345"
        )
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
