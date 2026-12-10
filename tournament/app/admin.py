from django.contrib import admin
from .models import Tournament, Application, Match

@admin.register(Tournament)
class TournamentAdmin(admin.ModelAdmin):
    list_display = ('title', 'date', 'creator')
    list_filter = ('date',)
    search_fields = ('title', 'description')

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('tournament', 'user', 'phone', 'created_at')
    list_filter = ('tournament', 'created_at')
    search_fields = ('user__username', 'phone', 'tournament__title')

@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ('tournament', 'stage', 'player1', 'player2', 'winner', 'is_finished')
    list_filter = ('tournament', 'stage', 'is_finished')
    search_fields = ('player1__username', 'player2__username', 'winner__username')
