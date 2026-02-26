from django import forms
from .models import Project, Task, Milestone, RevenueLog


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['name', 'category', 'vision', 'priority_score', 'status',
                  'monthly_revenue_goal', 'current_revenue', 'deadline']
        widgets = {
            'deadline': forms.DateInput(attrs={'type': 'date'}),
            'vision': forms.Textarea(attrs={'rows': 3}),
            'priority_score': forms.NumberInput(attrs={'min': 1, 'max': 10}),
        }

    def clean_priority_score(self):
        val = self.cleaned_data['priority_score']
        if not (1 <= val <= 10):
            raise forms.ValidationError("Priority must be between 1 and 10.")
        return val


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['project', 'title', 'due_date', 'effort_hours', 'priority', 'completed']
        widgets = {
            'due_date': forms.DateInput(attrs={'type': 'date'}),
        }


class MilestoneForm(forms.ModelForm):
    class Meta:
        model = Milestone
        fields = ['name', 'due_date', 'completed']
        widgets = {
            'due_date': forms.DateInput(attrs={'type': 'date'}),
        }


class RevenueLogForm(forms.ModelForm):
    class Meta:
        model = RevenueLog
        fields = ['date', 'amount', 'note']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
        }
