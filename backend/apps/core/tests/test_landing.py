from django.test import Client, TestCase
from django.urls import reverse


class LandingPageTests(TestCase):
    def test_home_returns_200_and_branding(self):
        client = Client()
        response = client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode()
        self.assertIn("Ibihub Bridge", content)
        self.assertIn("Enterprise Django Platform", content)
        self.assertIn("Maintained by Ibihub Bridge", content)
