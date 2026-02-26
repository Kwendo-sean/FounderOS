from django import forms
from .models import HabitLog


class HabitLogForm(forms.ModelForm):
    class Meta:
        model = HabitLog
        fields = ['date', 'gym', 'reading', 'deep_work_hours', 'weight', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }
