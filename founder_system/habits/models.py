from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta


class HabitLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='habit_logs')
    date = models.DateField(default=timezone.now)
    gym = models.BooleanField(default=False)
    reading = models.BooleanField(default=False)
    deep_work_hours = models.DecimalField(max_digits=4, decimal_places=1, default=0)
    weight = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ['user', 'date']
        ordering = ['-date']
        indexes = [models.Index(fields=['user', 'date'])]

    def __str__(self):
        return f"{self.user.username} — {self.date}"

    @property
    def distraction_free(self):
        return self.gym and self.reading and self.deep_work_hours >= 4

    @classmethod
    def get_streak(cls, user, field, as_of=None):
        """Calculate streak for a given boolean field."""
        if as_of is None:
            as_of = timezone.now().date()
        logs = cls.objects.filter(user=user, date__lte=as_of).order_by('-date')
        streak = 0
        check_date = as_of
        log_map = {l.date: l for l in logs[:60]}
        while True:
            log = log_map.get(check_date)
            if log and getattr(log, field):
                streak += 1
                check_date -= timedelta(days=1)
            else:
                break
        return streak

    @classmethod
    def get_deep_work_streak(cls, user, min_hours=4, as_of=None):
        if as_of is None:
            as_of = timezone.now().date()
        logs = cls.objects.filter(user=user, date__lte=as_of).order_by('-date')
        streak = 0
        check_date = as_of
        log_map = {l.date: l for l in logs[:60]}
        while True:
            log = log_map.get(check_date)
            if log and log.deep_work_hours >= min_hours:
                streak += 1
                check_date -= timedelta(days=1)
            else:
                break
        return streak
