from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient


class AuthApiTests(TestCase):
    def test_user_can_register_and_receive_token(self):
        response = APIClient().post(
            "/api/auth/register/",
            {"email": "new@example.com", "username": "new@example.com", "password": "password123"},
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertIn("token", response.data)
        self.assertTrue(User.objects.filter(email="new@example.com").exists())

    def test_register_normalizes_email_and_does_not_require_username(self):
        response = APIClient().post(
            "/api/auth/register/",
            {"email": "MixedCase@example.com", "password": "Morgan146@"},
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(User.objects.filter(email="mixedcase@example.com", username="mixedcase@example.com").exists())

    def test_duplicate_register_returns_validation_error(self):
        User.objects.create_user(username="taken@example.com", email="taken@example.com", password="password123")

        response = APIClient().post(
            "/api/auth/register/",
            {"email": "TAKEN@example.com", "password": "Morgan146@"},
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("email", response.data)

    def test_current_user_requires_authentication(self):
        response = APIClient().get("/api/auth/me/")

        self.assertEqual(response.status_code, 401)

    def test_current_user_returns_authenticated_identity(self):
        user = User.objects.create_user(username="me@example.com", email="me@example.com", password="password123")
        token = Token.objects.create(user=user)
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")

        response = client.get("/api/auth/me/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["email"], "me@example.com")
