import random
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.urls import reverse_lazy
from .models import Tournament, Application, Match


# 1. Відображення списку всіх турнірів
class TournamentListView(ListView):
    model = Tournament
    template_name = 'tournaments/list.html'
    context_object_name = 'tournaments'


# 2. Сторінка конкретного турніру (опис, учасники та сітка матчів)
class TournamentDetailView(DetailView):
    model = Tournament
    template_name = 'tournaments/detail.html'
    context_object_name = 'tournament'


# 3. Створення нового турніру
class TournamentCreateView(LoginRequiredMixin, CreateView):
    model = Tournament
    template_name = 'tournaments/create.html'
    fields = ['title', 'description', 'date']
    success_url = reverse_lazy('tournament_list')


# 4. Реєстрація на турнір (подача заявки гравцем)
class RegisterForTournamentView(LoginRequiredMixin, View):
    def post(self, request, tournament_id):
        tournament = get_object_or_404(Tournament, id=tournament_id)

        Application.objects.get_or_create(
            tournament=tournament,
            user=request.user,
            defaults={'phone': "+380000000000"}
        )
        return redirect('tournament_detail', pk=tournament.id)


# 5. Реєстрація нового акаунта на сайті
class SignUpView(CreateView):
    form_class = UserCreationForm
    template_name = 'tournaments/register.html'
    success_url = reverse_lazy('tournament_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        return response


# 6. Генерація турнірної сітки
class StartTournamentView(LoginRequiredMixin, View):
    def post(self, request, tournament_id):
        tournament = get_object_or_404(Tournament, id=tournament_id)

        applications = list(tournament.applications.all())

        if len(applications) < 2:
            return redirect('tournament_detail', pk=tournament.id)

        if tournament.matches.exists():
            return redirect('tournament_detail', pk=tournament.id)

        players = [app.user for app in applications]
        random.shuffle(players)

        count = len(players)
        if count <= 2:
            stage_name = "Фінал"
        elif count <= 4:
            stage_name = "1/2 фіналу"
        elif count <= 8:
            stage_name = "1/4 фіналу"
        else:
            stage_name = "1/8 фіналу"

        while len(players) >= 2:
            p1 = players.pop(0)
            p2 = players.pop(0)
            Match.objects.create(
                tournament=tournament,
                player1=p1,
                player2=p2,
                stage=stage_name
            )

        if players:
            lucky_player = players.pop(0)
            Match.objects.create(
                tournament=tournament,
                player1=lucky_player,
                player2=None,
                stage=stage_name,
                is_finished=True,
                winner=lucky_player,
                score1=1,
                score2=0
            )

        return redirect('tournament_detail', pk=tournament.id)
