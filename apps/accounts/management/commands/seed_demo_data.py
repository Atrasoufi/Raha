from datetime import time

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.audio.models import AudioCategory, AudioContent, AudioSession
from apps.breathing.models import BreathingExercise, BreathingSession
from apps.education.models import Article, ArticleCategory
from apps.games.models import Game, GameCategory, GameSession
from apps.mood.models import DailyActivity, Mood, MoodFactor
from apps.notifications.models import NotificationPreference, UserNotificationSettings
from apps.panic_support.models import PanicCategory, PanicGuide


class Command(BaseCommand):
    help = "Add safe Persian demo content and a local demo account."

    def handle(self, *args, **options):
        User = get_user_model()
        user, created = User.objects.get_or_create(
            email="demo@raha.local",
            defaults={"username": "دوست رها", "is_active": True},
        )
        if created:
            user.set_password("RahaDemo2026!")
            user.save(update_fields=["password"])

        exercises = [
            ("تنفس آرام ۴-۲-۶", "برای چند دقیقه، دم و بازدم را آرام و بدون فشار دنبال کن.", 4, 2, 6),
            ("مکث کوتاه", "یک تمرین کوتاه برای برگشتن به لحظه حال.", 3, 0, 4),
        ]
        for name, description, inhale, hold, exhale in exercises:
            exercise, _ = BreathingExercise.objects.get_or_create(
                name=name,
                defaults={"description": description, "inhale_time": inhale, "holding": hold, "exhale": exhale},
            )
            if not BreathingSession.objects.filter(
                user=user, breathing_exercise=exercise, status=BreathingSession.Status.COMPLETED
            ).exists():
                session = BreathingSession.objects.create(
                    user=user, breathing_exercise=exercise, planned_duration=180
                )
                session.status = BreathingSession.Status.COMPLETED
                session.ended_at = timezone.now()
                session.actual_duration = 164
                session.save(update_fields=["status", "ended_at", "actual_duration"])

        for name in ("خواب کافی", "گفت‌وگو با دوستان", "پیاده‌روی", "استراحت"):
            MoodFactor.objects.get_or_create(name=name)
        for name in ("نوشیدن آب", "کمی حرکت", "نوشتن احساسات", "تنفس آگاهانه"):
            DailyActivity.objects.get_or_create(name=name)
        Mood.objects.get_or_create(
            user=user,
            date=timezone.localdate(),
            defaults={"score": 4, "stress_level": 2, "sleep_quality": 4, "description": "امروز کمی برای خودم وقت گذاشتم."},
        )

        audio_category, _ = AudioCategory.objects.get_or_create(name="آرامش و طبیعت")
        audio, _ = AudioContent.objects.get_or_create(
            name="صدای آرام برای مکث",
            audio_category=audio_category,
            defaults={
                "description": "یک قطعه نمونه برای تست پخش‌کننده و ثبت زمان شنیدن.",
                "sound": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3",
            },
        )
        if not AudioSession.objects.filter(
            user=user, audio_content=audio, status=AudioSession.Status.COMPLETED
        ).exists():
            session = AudioSession.objects.create(
                user=user, audio_content=audio, last_position=86
            )
            session.status = AudioSession.Status.COMPLETED
            session.ended_at = timezone.now()
            session.save(update_fields=["status", "ended_at"])

        article_category, _ = ArticleCategory.objects.get_or_create(name="خودمراقبتی")
        Article.objects.get_or_create(
            title="وقتی ذهنت شلوغ است، از یک مکث کوچک شروع کن",
            article_category=article_category,
            defaults={
                "overview": "چند راه ساده برای مهربان‌تر بودن با خودت در روزهای پرازدحام.",
                "content": """لازم نیست همه‌چیز را یک‌باره حل کنی.\n\nچند نفس آرام بکش، شانه‌هایت را رها کن و فقط یک قدم کوچک انتخاب کن. اگر نگرانی‌ها ادامه‌دار یا شدید هستند، صحبت با متخصص سلامت روان می‌تواند کمک‌کننده باشد.""",
                "status": Article.Status.PUBLISHED,
                "published_at": timezone.now(),
            },
        )

        game_category, _ = GameCategory.objects.get_or_create(
            name="تمرکز و آرامش", defaults={"description": "فعالیت‌های کوتاه برای مکث و توجه."}
        )
        game, _ = Game.objects.get_or_create(
            slug="breathing-pause",
            defaults={"name": "مکث و توجه", "description": "یک دقیقه مکث کن و توجهت را به نفس‌ها برگردان."},
        )
        game.game_categories.add(game_category)
        if not GameSession.objects.filter(
            user=user, game=game, status=GameSession.Status.COMPLETED
        ).exists():
            session = GameSession.objects.create(user=user, game=game)
            session.status = GameSession.Status.COMPLETED
            session.ended_at = timezone.now()
            session.save(update_fields=["status", "ended_at"])

        panic_category, _ = PanicCategory.objects.get_or_create(name="آرام‌سازی در لحظه")
        guide, _ = PanicGuide.objects.get_or_create(
            content="""اگر اضطراب بالا رفت، پاهایت را روی زمین حس کن.\n\nبه‌آرامی دم بگیر و بازدم را کمی طولانی‌تر کن. پنج چیز که می‌بینی را نام ببر و اگر در خطر فوری هستی با خدمات اضطراری محل زندگی‌ات تماس بگیر."""
        )
        guide.categories.add(panic_category)

        UserNotificationSettings.objects.get_or_create(
            user=user, defaults={"is_enabled": True, "timezone": "Asia/Tehran"}
        )
        for notification_type, hour in (
            (NotificationPreference.NotificationType.MOOD_REMINDER, 20),
            (NotificationPreference.NotificationType.BREATHING_REMINDER, 10),
            (NotificationPreference.NotificationType.RELAXATION_REMINDER, 15),
        ):
            NotificationPreference.objects.get_or_create(
                user=user,
                notification_type=notification_type,
                defaults={"notification_time": time(hour, 0), "is_enabled": True},
            )

        self.stdout.write(self.style.SUCCESS("داده‌های نمونه رها آماده شد."))
        self.stdout.write("ورود آزمایشی: demo@raha.local / RahaDemo2026!")
