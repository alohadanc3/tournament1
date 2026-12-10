import random
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, View, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.urls import reverse_lazy
from django.contrib import messages

from .models import Tournament, Application, Match
from .forms import TournamentForm

# 1. Главная страница: список турниров (Пункт 7, 17)
class TournamentListView(ListView):
    model = Tournament
    template_name = 'tournaments/list.html'
    context_object_name = 'tournaments'

    def get_queryset(self):
        # Сортируем турниры по дате проведения
        return Tournament.objects.order_by('date')

# 2. Детальная страница турнира с оптимизацией запросов и флагом прав доступа (Пункт 9, 15, 17)
class TournamentDetailView(DetailView):
    model = Tournament
    template_name = 'tournaments/detail.html'
    context_object_name = 'tournament'

    def get_queryset(self):
        # Оптимизация SQL-запросов во избежание N+1 проблемы
        return Tournament.objects.prefetch_related(
            'applications__user',
            'matches__player1',
            'matches__player2',
            'matches__winner',
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        tournament = self.object
        user = self.request.user

        # Передаем в контекст флаг проверки прав на запуск
        context['can_start_tournament'] = (
            user.is_authenticated
            and (tournament.creator == user or user.is_staff)
        )
        return context

# 3. Создание нового турнира с автоматической привязкой автора (Пункт 12, 13)
class TournamentCreateView(LoginRequiredMixin, CreateView):
    model = Tournament
    template_name = 'tournaments/create.html'
    form_class = TournamentForm
    success_url = reverse_lazy('tournament_list')

    def form_valid(self, form):
        # Автором становится текущий залогиненный юзер
        form.instance.creator = self.request.user
        messages.success(self.request, 'Турнір успішно створено.')
        return super().form_valid(form)

# 4. Подача заявки с проверками и уведомлениями (Пункт 11)
class RegisterForTournamentView(LoginRequiredMixin, View):
    def post(self, request, tournament_id):
        tournament = get_object_or_404(Tournament, id=tournament_id)

        # Если матчи уже созданы, регистрироваться нельзя
        if tournament.matches.exists():
            messages.error(request, 'Турнір уже стартував. Подати заявку неможливо.')
            return redirect('tournament_detail', pk=tournament.id)

        # Создаем заявку с дефолтным номером телефона
        application, created = Application.objects.get_or_create(
            tournament=tournament,
            user=request.user,
            defaults={'phone': '+380000000000'}
        )

        if created:
            messages.success(request, 'Заявку на участь успішно подано.')
        else:
            messages.info(request, 'Ви вже подавали заявку на цей турнір.')

        return redirect('tournament_detail', pk=tournament.id)

# 5. Регистрация нового аккаунта (Пункт 5)
class SignUpView(CreateView):
    form_class = UserCreationForm
    template_name = 'tournaments/register.html'
    success_url = reverse_lazy('tournament_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object) # Авто-логин
        return response

# 6. Генерация турнирной сетки с проверкой организатора (Пункт 14)
class StartTournamentView(LoginRequiredMixin, View):
    def post(self, request, tournament_id):
        tournament = get_object_or_404(Tournament, id=tournament_id)

        # Стартовать турнир может только создатель или персонал
        if tournament.creator != request.user and not request.user.is_staff:
            messages.error(request, 'Тільки організатор може розпочати цей турнір.')
            return redirect('tournament_detail', pk=tournament.id)

        applications = list(tournament.applications.select_related('user'))

        if len(applications) < 2:
            messages.error(request, 'Для старту потрібно мінімум 2 учасники.')
            return redirect('tournament_detail', pk=tournament.id)

        if tournament.matches.exists():
            messages.info(request, 'Турнір уже стартував.')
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

        # Если нечетное число игроков — последний проходит дальше автоматически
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

        messages.success(request, 'Турнір розпочато, сітку згенеровано.')
        return redirect('tournament_detail', pk=tournament.id)

# 7. Страница личного профиля пользователя (Пункт 19)
class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = 'tournaments/profile.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        context['applications'] = Application.objects.filter(user=user).select_related('tournament')
        context['matches'] = Match.objects.filter(player1=user) | Match.objects.filter(player2=user)
        context['created_tournaments'] = Tournament.objects.filter(creator=user)
        return context
