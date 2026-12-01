from django.contrib import admin
from .models import Tournament, Application, Match

admin.site.register(Tournament)
admin.site.register(Application)
admin.site.register(Match)