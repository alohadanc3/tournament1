from django.contrib import admin
from django.urls import path
from app import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.TournamentListView.as_view(), name='tournament_list'),
    path('tournament/<int:pk>/', views.TournamentDetailView.as_view(), name='tournament_detail'),
    path('create/', views.TournamentCreateView.as_view(), name='create_tournament'),
    path('register/<int:tournament_id>/', views.RegisterForTournamentView.as_view(), name='register_for_tournament'),
    path('tournament/<int:tournament_id>/start/', views.StartTournamentView.as_view(), name='start_tournament'),
    path('signup/', views.SignUpView.as_view(), name='signup'),
]





