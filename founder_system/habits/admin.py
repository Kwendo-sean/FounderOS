from django.contrib import admin
from .models import HabitLog

@admin.register(HabitLog)
class HabitLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'date', 'gym', 'reading', 'deep_work_hours', 'weight']
    list_filter = ['gym', 'reading', 'date']
    search_fields = ['user__username']
