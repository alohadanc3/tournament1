from django import forms
from .models import Application, Tournament

class TournamentForm(forms.ModelForm):
    class Meta:
        model = Tournament
        fields = ['title', 'description', 'date']
        widgets = {
            'date': forms.DateTimeInput(
                attrs={'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M'
            ),
        }

class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['phone']
        widgets = {
            'phone': forms.TextInput(attrs={
                'placeholder': '+380XXXXXXXXX'
            }),
        }
