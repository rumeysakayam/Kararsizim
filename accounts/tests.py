from django.test import Client, TestCase

from .models import User


class AccountFlowTests(TestCase):
    password = "FilmGecesi!2026_uzun"

    def signup(self, email="Test@Example.com", username="Çınar_7", **fields):
        return self.client.post("/kayit/", {
            "email": email,
            "username": username,
            "password1": self.password,
            "password2": self.password,
            **fields,
        })

    def test_signup_login_logout_and_email_privacy(self):
        self.assertRedirects(self.signup(), "/")
        account = User.objects.get()
        self.assertEqual(account.email, "test@example.com")
        self.assertTrue(account.check_password(self.password))
        home = self.client.get("/")
        self.assertContains(home, "Çınar_7")
        self.assertNotContains(home, account.email)
        self.assertEqual(self.client.get("/cikis/").status_code, 405)
        self.assertRedirects(self.client.post("/cikis/"), "/")
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertRedirects(self.client.post("/giris/", {
            "username": " TEST@EXAMPLE.COM ",
            "password": self.password,
        }), "/")

    def test_case_insensitive_duplicates(self):
        self.signup()
        same_email = self.signup("TEST@example.com", "baskasi")
        self.assertContains(same_email, "Bu e-posta zaten kullanılıyor.")
        same_name = self.signup("other@example.com", "çınar_7")
        self.assertContains(same_name, "Bu kullanıcı adı zaten kullanılıyor.")
        self.assertEqual(User.objects.count(), 1)

    def test_unsafe_redirect_is_ignored(self):
        self.assertRedirects(self.signup(next="https://example.org/"), "/")
        self.assertRedirects(self.client.post("/giris/", {
            "username": "test@example.com",
            "password": self.password,
            "next": "//example.org/",
        }), "/")

    def test_account_posts_require_csrf(self):
        client = Client(enforce_csrf_checks=True)
        for url in ("/kayit/", "/giris/", "/cikis/"):
            with self.subTest(url=url):
                self.assertEqual(client.post(url).status_code, 403)
