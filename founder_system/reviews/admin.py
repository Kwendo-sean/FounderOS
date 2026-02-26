from django.contrib import admin
from .models import WeeklyReview

@admin.register(WeeklyReview)
class WeeklyReviewAdmin(admin.ModelAdmin):
    list_display = ['user', 'week_start', 'revenue_for_week', 'created_at']
    list_filter = ['week_start']
    search_fields = ['user__username', 'wins', 'lessons']
