from django import forms
from .models import WeeklyReview


class WeeklyReviewForm(forms.ModelForm):
    class Meta:
        model = WeeklyReview
        fields = ['week_start', 'wins', 'lessons', 'revenue_for_week', 'reflection_notes']
        widgets = {
            'week_start': forms.DateInput(attrs={'type': 'date'}),
            'wins': forms.Textarea(attrs={'rows': 4}),
            'lessons': forms.Textarea(attrs={'rows': 4}),
            'reflection_notes': forms.Textarea(attrs={'rows': 4}),
        }
