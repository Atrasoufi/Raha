from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase

from apps.breathing.models import BreathingExercise, BreathingSession


class BreathingModelRegressionTests(TestCase):
    def test_session_uses_planned_and_actual_duration_fields(self):
        user = get_user_model().objects.create_user(email="breath@example.com", password="test-pass")
        exercise = BreathingExercise.objects.create(
            name="Gentle breathing", description="A short grounding practice",
            inhale_time=4, holding=2, exhale=6,
        )
        session = BreathingSession.objects.create(
            user=user, breathing_exercise=exercise, planned_duration=120,
        )
        self.assertEqual(session.planned_duration, 120)
        self.assertEqual(session.actual_duration, 0)

    def test_session_rejects_zero_planned_duration(self):
        user = get_user_model().objects.create_user(email="breath2@example.com", password="test-pass")
        exercise = BreathingExercise.objects.create(
            name="Pause", description="Pause", inhale_time=2, holding=0, exhale=2,
        )
        with self.assertRaises(IntegrityError), transaction.atomic():
            BreathingSession.objects.create(
                user=user, breathing_exercise=exercise, planned_duration=0,
            )
