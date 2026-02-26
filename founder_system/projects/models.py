from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Project(models.Model):
    CATEGORY_CHOICES = [('Tech', 'Tech'), ('Business', 'Business'), ('Personal', 'Personal')]
    STATUS_CHOICES = [('Active', 'Active'), ('Paused', 'Paused'), ('Completed', 'Completed')]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='projects')
    name = models.CharField(max_length=200)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='Tech')
    vision = models.TextField(blank=True)
    priority_score = models.IntegerField(default=5)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Active')
    monthly_revenue_goal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    current_revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    deadline = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-priority_score', 'deadline']
        indexes = [models.Index(fields=['user', 'status'])]

    def __str__(self):
        return self.name

    @property
    def progress_percentage(self):
        total = self.tasks.count()
        if total == 0:
            return 0
        completed = self.tasks.filter(completed=True).count()
        return int((completed / total) * 100)

    @property
    def revenue_percentage(self):
        if not self.monthly_revenue_goal or self.monthly_revenue_goal == 0:
            return 0
        return min(int((self.current_revenue / self.monthly_revenue_goal) * 100), 100)

    @property
    def days_until_deadline(self):
        if not self.deadline:
            return None
        delta = self.deadline - timezone.now().date()
        return delta.days


class Milestone(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='milestones')
    name = models.CharField(max_length=200)
    due_date = models.DateField(null=True, blank=True)
    completed = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.project.name} — {self.name}"


class Task(models.Model):
    PRIORITY_CHOICES = [('Low', 'Low'), ('Medium', 'Medium'), ('High', 'High')]

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=300)
    due_date = models.DateField(null=True, blank=True)
    effort_hours = models.DecimalField(max_digits=5, decimal_places=1, default=1.0)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='Medium')
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [models.Index(fields=['project', 'completed', 'due_date'])]

    def __str__(self):
        return self.title

    @property
    def priority_weight(self):
        weights = {'High': 3, 'Medium': 2, 'Low': 1}
        return weights.get(self.priority, 1)

    @property
    def urgency_score(self):
        if not self.due_date:
            return 0
        days = (self.due_date - timezone.now().date()).days
        if days <= 0:
            return 10
        elif days <= 3:
            return 8
        elif days <= 7:
            return 6
        elif days <= 14:
            return 4
        return 2


class RevenueLog(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='revenue_logs')
    date = models.DateField(default=timezone.now)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    note = models.CharField(max_length=500, blank=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"{self.project.name} — ${self.amount} on {self.date}"
