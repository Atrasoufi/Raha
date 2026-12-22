from django.test import TestCase

from apps.panic_support.models import PanicGuide


class PanicGuideRegressionTests(TestCase):
    def test_string_representation_uses_content(self):
        guide = PanicGuide(content="A steady breath can help you ground yourself.")
        self.assertEqual(str(guide), "A steady breath can help you ground yourself.")
