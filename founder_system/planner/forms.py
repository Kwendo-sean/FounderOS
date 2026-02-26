from django import forms


class PlannerForm(forms.Form):
    available_hours = forms.DecimalField(
        min_value=1, max_value=24, decimal_places=1,
        label="Available Hours Today",
        widget=forms.NumberInput(attrs={'step': '0.5', 'min': '1', 'max': '24'})
    )
