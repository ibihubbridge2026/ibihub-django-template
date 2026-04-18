import json

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

User = get_user_model()


class AuthAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_register_login_profile_refresh_flow(self):
        reg_url = reverse("users:register")
        payload = {
            "username": "alice",
            "email": "alice@example.com",
            "password": "ComplexPassw0rd!",
            "password_confirm": "ComplexPassw0rd!",
            "first_name": "Ali",
            "last_name": "Ce",
        }
        r = self.client.post(
            reg_url,
            data=json.dumps(payload),
            content_type="application/json",
        )
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r.json()["username"], "alice")

        login_url = reverse("users:login")
        lr = self.client.post(
            login_url,
            data=json.dumps({"username": "alice", "password": "ComplexPassw0rd!"}),
            content_type="application/json",
        )
        self.assertEqual(lr.status_code, status.HTTP_200_OK)
        body = lr.json()
        self.assertIn("access", body)
        self.assertIn("refresh", body)
        self.assertEqual(body["user"]["email"], "alice@example.com")

        access = body["access"]
        refresh = body["refresh"]

        profile_url = reverse("users:profile")
        pr = self.client.get(
            profile_url,
            HTTP_AUTHORIZATION=f"Bearer {access}",
        )
        self.assertEqual(pr.status_code, status.HTTP_200_OK)
        self.assertEqual(pr.json()["username"], "alice")

        patch = self.client.patch(
            profile_url,
            data=json.dumps({"first_name": "Alice"}),
            content_type="application/json",
            HTTP_AUTHORIZATION=f"Bearer {access}",
        )
        self.assertEqual(patch.status_code, status.HTTP_200_OK)
        self.assertEqual(patch.json()["first_name"], "Alice")

        refresh_url = reverse("users:refresh")
        rr = self.client.post(
            refresh_url,
            data=json.dumps({"refresh": refresh}),
            content_type="application/json",
        )
        self.assertEqual(rr.status_code, status.HTTP_200_OK)
        self.assertIn("access", rr.json())

    def test_register_password_mismatch(self):
        url = reverse("users:register")
        r = self.client.post(
            url,
            data=json.dumps(
                {
                    "username": "bob",
                    "email": "bob@example.com",
                    "password": "ComplexPassw0rd!",
                    "password_confirm": "other",
                },
            ),
            content_type="application/json",
        )
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)
