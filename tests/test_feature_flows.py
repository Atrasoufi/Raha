from datetime import date, time

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.audio.models import AudioCategory, AudioContent, AudioSession
from apps.breathing.models import BreathingExercise, BreathingSession
from apps.education.models import Article, ArticleCategory
from apps.games.models import Game, GameCategory, GameSession
from apps.mood.models import Mood
from apps.notifications.models import NotificationPreference
from apps.panic_support.models import PanicCategory, PanicGuide


class EmptyFeaturePageTests(TestCase):
    def test_public_feature_lists_have_persian_empty_states(self):
        cases = (
            ("breathing_exercises", "فعلاً تمرینی آماده نیست"),
            ("audio-content", "هنوز صدایی اینجا نیست"),
            ("audio-category", "هنوز دسته‌ای ساخته نشده"),
            ("article_list", "مطالب تازه در راه‌اند"),
            ("article_categories", "دسته‌ای برای نمایش نداریم"),
            ("game_list", "بازی‌ای آماده نشده"),
            ("game_category_list", "دسته‌ای برای بازی‌ها نداریم"),
            ("panic_guide_list", "تنها نیستی"),
            ("panic_category_list", "دسته‌ای برای راهنماها نیست"),
        )
        for route, empty_message in cases:
            with self.subTest(route=route):
                response = self.client.get(reverse(route))
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, empty_message)

    def test_private_empty_pages_prompt_for_login(self):
        for route in (
            "mood_list", "mood_create", "breathing_session_list", "report_dashboard",
            "notification_settings", "notification_preferences", "notification_history",
        ):
            with self.subTest(route=route):
                response = self.client.get(reverse(route))
                self.assertEqual(response.status_code, 302)
                self.assertIn(reverse("login"), response["Location"])

    def test_logged_in_empty_private_pages_render(self):
        user = get_user_model().objects.create_user(email="empty@example.com", password="Strong-test-password-1!")
        self.client.force_login(user)
        for route in (
            "mood_list", "mood_create", "breathing_session_list", "report_dashboard",
            "notification_settings", "notification_preferences", "notification_history",
        ):
            with self.subTest(route=route):
                self.assertEqual(self.client.get(reverse(route)).status_code, 200)
        mood_response = self.client.get(reverse("mood_list"))
        self.assertContains(mood_response, "ثبت اولین حال")


class FeatureFlowTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            email="features@example.com", password="Strong-feature-password-1!"
        )
        self.client.force_login(self.user)
        self.exercise = BreathingExercise.objects.create(
            name="تنفس آرام", description="دم و بازدم آرام.", inhale_time=4, holding=2, exhale=6
        )
        self.audio_category = AudioCategory.objects.create(name="طبیعت")
        self.audio = AudioContent.objects.create(
            name="باران آرام", description="صدای آرام باران.",
            sound="https://example.com/rain.mp3", audio_category=self.audio_category,
        )
        self.article_category = ArticleCategory.objects.create(name="خودمراقبتی")
        self.article = Article.objects.create(
            title="یک مکث کوتاه", overview="راهنمای کوتاه", content="محتوا",
            article_category=self.article_category, status=Article.Status.PUBLISHED,
            published_at="2026-01-01T12:00:00Z",
        )
        self.game_category = GameCategory.objects.create(name="آرامش")
        self.game = Game.objects.create(name="مکث", slug="pause", description="یک دقیقه مکث.")
        self.game.game_categories.add(self.game_category)
        self.panic_category = PanicCategory.objects.create(name="آرام‌سازی")
        self.guide = PanicGuide.objects.create(content="پاهایت را روی زمین حس کن.")
        self.guide.categories.add(self.panic_category)

    def test_breathing_start_finish_and_feedback(self):
        response = self.client.post(reverse("breathing_session_start"), {
            "pk": self.exercise.pk, "planned_duration": 90,
        })
        self.assertEqual(response.status_code, 200)
        session = response.context["session"]
        self.assertContains(response, "شروع تمرین")
        response = self.client.post(reverse("breathing_session_finish"), {
            "session_id": session.pk, "breathing_status": BreathingSession.Status.COMPLETED,
        })
        self.assertEqual(response.status_code, 200)
        response = self.client.post(reverse("breathing_session_feedback"), {
            "session_id": session.pk, "feedback": BreathingSession.Feedback.IMPROVED,
            "feedback_note": "کمی آرام‌تر شدم",
        })
        self.assertEqual(response.status_code, 200)
        session.refresh_from_db()
        self.assertEqual(session.feedback, BreathingSession.Feedback.IMPROVED)

    def test_mood_create_list_and_update(self):
        payload = {"score": 4, "stress_level": 2, "sleep_quality": 3, "description": "روز آرامی بود", "date": "2026-12-20"}
        response = self.client.post(reverse("mood_create"), payload)
        self.assertRedirects(response, reverse("mood_list"))
        mood = Mood.objects.get(user=self.user, date=date(2026, 12, 20))
        self.assertContains(self.client.get(reverse("mood_list")), "حال 4/5")
        self.assertContains(self.client.get(reverse("mood_detail", kwargs={"pk": mood.pk})), "روز آرامی بود")
        payload["score"] = 5
        response = self.client.post(reverse("mood_update", kwargs={"pk": mood.pk}), payload)
        self.assertRedirects(response, reverse("mood_list"))
        mood.refresh_from_db()
        self.assertEqual(mood.score, 5)

    def test_audio_player_session_status_transitions(self):
        detail = self.client.get(reverse("audio-detail", kwargs={"pk": self.audio.pk}))
        self.assertEqual(detail.status_code, 200)
        for status, position in ((AudioSession.Status.PLAYING, 0), (AudioSession.Status.PAUSED, 12), (AudioSession.Status.COMPLETED, 48)):
            response = self.client.post(reverse("audio-session"), {
                "pk": self.audio.pk, "audio_status": status, "audio_position": position,
            })
            self.assertEqual(response.status_code, 200)
        session = AudioSession.objects.get(user=self.user, audio_content=self.audio)
        self.assertEqual(session.status, AudioSession.Status.COMPLETED)
        self.assertEqual(session.last_position, 48)

    def test_education_panic_game_reports_and_notification_pages(self):
        routes = (
            reverse("article_list"), reverse("article_detail", kwargs={"pk": self.article.pk}),
            reverse("panic_guide_list"), reverse("panic_guide_detail", kwargs={"pk": self.guide.pk}),
            reverse("panic_category_guides", kwargs={"category_id": self.panic_category.pk}),
            reverse("game_list"), reverse("game_category_list"),
            reverse("game_category_detail", kwargs={"category_id": self.game_category.pk}),
            reverse("game_detail", kwargs={"slug": self.game.slug}), reverse("report_dashboard"),
            reverse("notification_settings"), reverse("notification_preferences"), reverse("notification_history"),
        )
        for path in routes:
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)

        self.client.post(reverse("game_session_start", kwargs={"slug": self.game.slug}))
        detail = self.client.get(reverse("game_detail", kwargs={"slug": self.game.slug}))
        session = detail.context["active_session"]
        response = self.client.post(reverse("game_session_finish"), {"session_id": session.pk, "status": GameSession.Status.COMPLETED})
        self.assertRedirects(response, reverse("game_list"))

        response = self.client.post(reverse("notification_settings"), {"is_enabled": "on", "timezone": "Asia/Tehran"})
        self.assertRedirects(response, reverse("notification_settings"))
        preference = NotificationPreference.objects.create(
            user=self.user, notification_type=NotificationPreference.NotificationType.MOOD_REMINDER,
            notification_time=time(9, 0),
        )
        response = self.client.post(reverse("notification_preference_update", kwargs={"pk": preference.pk}), {
            "is_enabled": "on", "notification_time": "10:30",
        })
        self.assertRedirects(response, reverse("notification_preferences"))
