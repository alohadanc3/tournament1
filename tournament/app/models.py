from django.db import models
from django.contrib.auth.models import User

class Tournament(models.Model):
    creator = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_tournaments',
        null=True,
        blank=True,
        verbose_name='Організатор'
    )

    title = models.CharField(max_length=200, verbose_name="Название турнира")
    description = models.TextField(verbose_name="Описание и правила")
    date = models.DateTimeField(verbose_name="Дата проведения")

    def __str__(self):
        return self.title


class Application(models.Model):
    tournament = models.ForeignKey(Tournament, on_delete=models.CASCADE, related_name="applications", verbose_name="Турнир")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Игрок")
    phone = models.CharField(max_length=20, verbose_name="Телефон для связи")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата подачи")

    class Meta:
        # Защита: один игрок может подать только одну заявку на конкретный турнир
        unique_together = ('tournament', 'user')

    def __str__(self):
        return f"Заявка от {self.user.username} на {self.tournament.title}"


class Match(models.Model):
    tournament = models.ForeignKey(Tournament, on_delete=models.CASCADE, related_name="matches", verbose_name="Турнір")
    player1 = models.ForeignKey(User, on_delete=models.CASCADE, related_name="matches_as_p1", verbose_name="Гравець 1")
    player2 = models.ForeignKey(User, on_delete=models.CASCADE, related_name="matches_as_p2", verbose_name="Гравець 2",
                                null=True, blank=True)

    score1 = models.IntegerField(default=0, verbose_name="Рахунок Гравця 1")
    score2 = models.IntegerField(default=0, verbose_name="Рахунок Гравця 2")

    winner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="won_matches",
                               verbose_name="Переможець")
    stage = models.CharField(max_length=50, default="1/8", verbose_name="Стадія (Раунд)")
    is_finished = models.BooleanField(default=False, verbose_name="Завершено")

    def __str__(self):
        p2_name = self.player2.username if self.player2 else "Очікується"
        return f"{self.stage} в {self.tournament.title}: {self.player1.username} vs {p2_name}"

