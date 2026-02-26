from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta


def get_week_start():
    today = timezone.now().date()
    return today - timedelta(days=today.weekday())


class WeeklyReview(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='weekly_reviews')
    week_start = models.DateField(default=get_week_start)
    wins = models.TextField(blank=True)
    lessons = models.TextField(blank=True)
    revenue_for_week = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    reflection_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-week_start']
        unique_together = ['user', 'week_start']

    def __str__(self):
        return f"{self.user.username} — Week of {self.week_start}"

    @property
    def week_end(self):
        return self.week_start + timedelta(days=6)

    def get_weekly_summary(self):
        from projects.models import Task
        from habits.models import HabitLog
        week_end = self.week_end
        tasks = Task.objects.filter(
            project__user=self.user,
            due_date__range=[self.week_start, week_end]
        )
        habit_logs = HabitLog.objects.filter(
            user=self.user,
            date__range=[self.week_start, week_end]
        )
        return {
            'total_tasks': tasks.count(),
            'completed_tasks': tasks.filter(completed=True).count(),
            'gym_days': habit_logs.filter(gym=True).count(),
            'reading_days': habit_logs.filter(reading=True).count(),
            'total_deep_work': sum(l.deep_work_hours for l in habit_logs),
            'distraction_free_days': sum(1 for l in habit_logs if l.distraction_free),
        }
