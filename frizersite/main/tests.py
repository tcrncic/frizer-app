from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Termin, Frizer, Usluga
from datetime import date

# Create your tests here.

class AuthTests(TestCase):

    def test_register_user(self):
        response = self.client.post(reverse("register"), {
            "username": "testuser",
            "password1": "Testpass123!",
            "password2": "Testpass123!"
        })

        self.assertEqual(response.status_code, 302) #redir
        self.assertTrue(User.objects.filter(username="testuser").exists())

    def test_login_user(self):
        User.objects.create_user(username="testuser", password="Testpass123!")

        response = self.client.post(reverse("login"), {
            "username": "testuser",
            "password": "Testpass123!"
        })

        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.wsgi_request.user.is_authenticated)

class DashboardTests(TestCase):

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith("/accounts/login/"))

class TerminTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="Testpass123!"
        )

        self.frizer = Frizer.objects.create(
            ime="Marko",
            prezime="Marić",
            telefon="0912345678",
            zaposlen_od=date(2023, 1, 1)
        )

        self.usluga = Usluga.objects.create(
            naziv="Šišanje",
            trajanje=30,
            cijena=15.00,
            opis="Test opis"
        )

    def test_create_termin(self):
        self.client.login(username="testuser", password="Testpass123!")

        response = self.client.post(reverse("termin_create"), {
            "frizer": self.frizer.id,
            "usluga": self.usluga.id,
            "datum": date.today(),
            "vrijeme": "23:59",
            "napomena": "Test napomena"
        })

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Termin.objects.count(), 1)

    def test_create_termin_bad(self):
        self.client.login(username="testuser", password="Testpass123!")

        response = self.client.post(reverse("termin_create"), {
            "frizer": self.frizer.id,
            "usluga": self.usluga.id,
            "datum": date.today(),
            "vrijeme": "00:00",
            "napomena": "Test napomena"
        })

        self.assertEqual(response.status_code, 200) #err
        self.assertEqual(Termin.objects.count(), 0)
        self.assertContains(response, "Datum i vrijeme ne mogu biti u prošlosti.")