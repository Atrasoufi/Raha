from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse


class AccountFlowTests(TestCase):
    def test_successful_login_redirects_to_working_profile(self):
        user = get_user_model().objects.create_user(
            email="profile@example.com", password="Secure-profile-password-72!"
        )
        response = self.client.post(reverse("login"), {
            "username": user.email,
            "password": "Secure-profile-password-72!",
        })
        self.assertRedirects(response, reverse("profile"))
        profile = self.client.get(reverse("profile"))
        self.assertEqual(profile.status_code, 200)
        self.assertContains(profile, user.email)
        self.assertContains(profile, reverse("breathing_exercises"))

    def test_profile_requires_login_and_returns_there_after_login(self):
        response = self.client.get(reverse("profile"))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('profile')}")

    def test_logout_redirects_to_landing(self):
        user = get_user_model().objects.create_user(
            email="logout@example.com", password="Secure-logout-password-72!"
        )
        self.client.force_login(user)
        response = self.client.post(reverse("logout"))
        self.assertRedirects(response, reverse("landing"))
        self.assertEqual(self.client.get(reverse("profile")).status_code, 302)

    def test_login_page_uses_existing_template(self):
        response = self.client.get(reverse("login"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "accounts/user_login.html")

    def test_password_reset_page_uses_project_form_and_template(self):
        response = self.client.get(reverse("password_reset"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "accounts/password_reset.html")

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_registration_creates_inactive_user_and_otp(self):
        response = self.client.post(reverse("register"), {
            "email": "calm@example.com",
            "username": "calm-user",
            "password1": "A-safe-test-password-927!",
            "password2": "A-safe-test-password-927!",
        })
        self.assertRedirects(response, reverse("verify-otp"))
        user = get_user_model().objects.get(email="calm@example.com")
        self.assertFalse(user.is_active)
        self.assertEqual(user.otps.count(), 1)
