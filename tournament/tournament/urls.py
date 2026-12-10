from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path
from app import views

urlpatterns = [
    path('admin/', admin.site.urls),
    # Главная страница со списком турниров
    path('', views.TournamentListView.as_view(), name='tournament_list'),
    # Страница входа (использует кастомный путь к шаблону)
    path(
        'login/',
        LoginView.as_view(template_name='tournaments/login.html'),
        name='login'
    ),
    # Выход из аккаунта
    path(
        'logout/',
        LogoutView.as_view(),
        name='logout'
    ),

    # Регистрация нового пользователя
    path('signup/', views.SignUpView.as_view(), name='signup'),
    # Детальная страница турнира
    path(
        'tournament/<int:pk>/',
        views.TournamentDetailView.as_view(),
        name='tournament_detail'
    ),
    # Создание нового турнира (защищено LoginRequiredMixin)
    path(
        'create/',
        views.TournamentCreateView.as_view(),
        name='create_tournament'
    ),
    # Подача заявки на турнир
    path(
        'register/<int:tournament_id>/',
        views.RegisterForTournamentView.as_view(),
        name='register_for_tournament'
    ),
    # Старт турнира и генерация турнирной сетки
    path(
        'tournament/<int:tournament_id>/start/',
        views.StartTournamentView.as_view(),
        name='start_tournament'
    ),
    # Личный профиль пользователя (Пункт 19)
    path('profile/', views.ProfileView.as_view(), name='profile'),
]





