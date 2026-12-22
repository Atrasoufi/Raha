from datetime import date, time

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.audio.models import AudioCategory, AudioContent
from apps.breathing.models import BreathingExercise
from apps.education.models import Article, ArticleCategory
from apps.games.models import Game, GameCategory
from apps.mood.models import Mood
from apps.notifications.models import NotificationPreference
from apps.panic_support.models import PanicCategory, PanicGuide


class RouteSmokeTests(TestCase):
    """Exercise each user-facing GET route with realistic detail fixtures."""

    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.user = User.objects.create_user(
            email="smoke@example.com", password="Smoke-test-password-842!"
        )
        cls.exercise = BreathingExercise.objects.create(
            name="آرامش کوتاه", description="تنفس آرام", inhale_time=4, holding=2, exhale=6
        )
        cls.mood = Mood.objects.create(
            user=cls.user, score=4, stress_level=2, sleep_quality=4,
            description="خوب‌ترم", date=date(2026, 1, 2),
        )
        cls.audio_category = AudioCategory.objects.create(name="طبیعت")
        cls.audio = AudioContent.objects.create(
            name="باران", description="صدای باران", sound="https://example.com/rain.mp3",
            audio_category=cls.audio_category,
        )
        cls.article_category = ArticleCategory.objects.create(name="خودمراقبتی")
        cls.article = Article.objects.create(
            title="مکث", overview="مقدمه", content="محتوای راهنما",
            article_category=cls.article_category, status=Article.Status.PUBLISHED,
            published_at="2026-01-01T12:00:00Z",
        )
        cls.panic_category = PanicCategory.objects.create(name="آرام‌سازی")
        cls.panic_guide = PanicGuide.objects.create(content="به‌آرامی نفس بکش.")
        cls.panic_guide.categories.add(cls.panic_category)
        cls.game_category = GameCategory.objects.create(name="تمرکز")
        cls.game = Game.objects.create(
            name="بازی آرام", slug="calm-game", description="تمرین تمرکز",
        )
        cls.game.game_categories.add(cls.game_category)
        cls.preference = NotificationPreference.objects.create(
            user=cls.user,
            notification_type=NotificationPreference.NotificationType.MOOD_REMINDER,
            notification_time=time(9, 0),
        )

    def test_anonymous_get_routes(self):
        expected = {
            "landing": 200, "about": 200, "logout": 405, "profile": 302,
            "register": 200, "verify-otp": 200, "login": 200,
            "password_reset": 200, "password_reset_done": 200,
            "password_reset_confirm": 200, "password_reset_complete": 200,
            "mood_list": 302, "mood_create": 302, "mood_detail": 302,
            "mood_update": 302, "mood_factors": 302, "daily_activities": 302,
            "panic_guide_list": 200, "panic_guide_detail": 200,
            "panic_category_list": 200, "panic_category_guides": 200,
            "breathing_exercises": 200, "breathing_exercise_detail": 200,
            "breathing_session_start": 302, "breathing_session_finish": 302,
            "breathing_session_feedback": 302, "breathing_session_list": 302,
            "audio-content": 200, "audio-category": 200, "audio-detail": 200,
            "audio-session": 302,
            "article_list": 200, "article_detail": 200, "article_categories": 200,
            "category_articles": 200,
            "game_list": 200, "game_category_list": 200,
            "game_category_detail": 200, "game_detail": 200,
            "game_session_start": 302, "game_session_finish": 302,
            "notification_settings": 302, "notification_preferences": 302,
            "notification_preference_update": 302, "notification_history": 302,
            "report_dashboard": 302,
        }
        kwargs = self.route_kwargs()
        for name, status in expected.items():
            with self.subTest(route=name):
                response = self.client.get(reverse(name, kwargs=kwargs.get(name, {})))
                self.assertEqual(response.status_code, status, response.content[:300])

    def test_authenticated_get_routes(self):
        self.client.force_login(self.user)
        kwargs = self.route_kwargs()
        names = [
            "landing", "about", "logout", "profile", "register", "verify-otp", "login",
            "password_reset", "password_reset_done", "password_reset_confirm",
            "password_reset_complete", "mood_list", "mood_create", "mood_detail",
            "mood_update", "mood_factors", "daily_activities", "panic_guide_list",
            "panic_guide_detail", "panic_category_list", "panic_category_guides",
            "breathing_exercises", "breathing_exercise_detail", "breathing_session_start",
            "breathing_session_finish", "breathing_session_feedback", "breathing_session_list",
            "audio-content", "audio-category", "audio-detail", "audio-session",
            "article_list", "article_detail", "article_categories", "category_articles",
            "game_list", "game_category_list", "game_category_detail", "game_detail",
            "game_session_start", "game_session_finish", "notification_settings",
            "notification_preferences", "notification_preference_update", "notification_history",
            "report_dashboard",
        ]
        post_only = {
            "breathing_session_start", "breathing_session_finish",
            "breathing_session_feedback", "audio-session", "game_session_start",
            "game_session_finish",
        }
        for name in names:
            with self.subTest(route=name):
                response = self.client.get(reverse(name, kwargs=kwargs.get(name, {})))
                expected = 405 if name in post_only or name == "logout" else 200
                self.assertEqual(response.status_code, expected, response.content[:300])

    def test_static_files_are_resolvable(self):
        from django.contrib.staticfiles import finders

        for path in ("css/base.css", "css/pages/landing.css", "css/pages/auth.css", "css/dist/tailwind.css", "js/main.js", "images/favicon.svg"):
            with self.subTest(path=path):
                self.assertIsNotNone(finders.find(path))

    def test_auth_markup_has_translated_fields_and_design_styles(self):
        response = self.client.get(reverse("register"))
        html = response.content.decode()
        self.assertContains(response, "css/dist/tailwind.css")
        self.assertContains(response, "css/pages/auth.css")
        self.assertContains(response, "auth-wrapper")
        self.assertContains(response, "ایمیل")
        self.assertContains(response, "رمز عبور")
        self.assertNotContains(response, "Password confirmation")
        self.assertNotContains(response, "Your password")
        self.assertIn('dir="rtl"', html)

    def test_admin_model_get_pages(self):
        from django.contrib import admin

        staff = get_user_model().objects.create_superuser(
            email="route-admin@example.com", password="Smoke-admin-password-842!"
        )
        self.assertEqual(self.client.get(reverse("admin:login")).status_code, 200)
        self.client.force_login(staff)
        self.assertEqual(self.client.get(reverse("admin:index")).status_code, 200)
        for model in admin.site._registry:
            opts = model._meta
            for action in ("changelist", "add"):
                name = f"admin:{opts.app_label}_{opts.model_name}_{action}"
                with self.subTest(route=name):
                    response = self.client.get(reverse(name))
                    self.assertEqual(response.status_code, 200, response.content[:300])

    def route_kwargs(self):
        return {
            "password_reset_confirm": {"uidb64": "MQ", "token": "invalid-token"},
            "mood_detail": {"pk": self.mood.pk},
            "mood_update": {"pk": self.mood.pk},
            "panic_guide_detail": {"pk": self.panic_guide.pk},
            "panic_category_guides": {"category_id": self.panic_category.pk},
            "breathing_exercise_detail": {"pk": self.exercise.pk},
            "audio-detail": {"pk": self.audio.pk},
            "article_detail": {"pk": self.article.pk},
            "category_articles": {"category_id": self.article_category.pk},
            "game_category_detail": {"category_id": self.game_category.pk},
            "game_detail": {"slug": self.game.slug},
            "game_session_start": {"slug": self.game.slug},
            "notification_preference_update": {"pk": self.preference.pk},
        }
