from django.test import TestCase
from django.utils import timezone
from .models import Tournament

class TournamentModelTest(TestCase):
    def setUp(self):
        Tournament.objects.create(
            title="Турнір з CS2",
            description="Опис правил",
            date=timezone.now()
        )

    def test_string_representation(self):
        tournament = Tournament.objects.get(id=1)
        self.assertEqual(str(tournament), "Турнір з CS2")

