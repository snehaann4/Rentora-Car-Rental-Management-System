
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User


class RentoraTests(TestCase):

    def test_home_page_loads(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)

    def test_login_page_loads(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)

    def test_cars_page_requires_login(self):
        response = self.client.get(reverse('cars'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)
