from django.contrib import admin
from .models import Project, Task, Milestone, RevenueLog


class TaskInline(admin.TabularInline):
    model = Task
    extra = 0
    fields = ['title', 'priority', 'due_date', 'effort_hours', 'completed']


class MilestoneInline(admin.TabularInline):
    model = Milestone
    extra = 0


class RevenueLogInline(admin.TabularInline):
    model = RevenueLog
    extra = 0


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'category', 'status', 'priority_score', 'deadline', 'progress_percentage']
    list_filter = ['status', 'category', 'priority_score']
    search_fields = ['name', 'vision']
    inlines = [TaskInline, MilestoneInline, RevenueLogInline]


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'project', 'priority', 'due_date', 'effort_hours', 'completed']
    list_filter = ['priority', 'completed']
    search_fields = ['title']


@admin.register(Milestone)
class MilestoneAdmin(admin.ModelAdmin):
    list_display = ['name', 'project', 'due_date', 'completed']
    list_filter = ['completed']


@admin.register(RevenueLog)
class RevenueLogAdmin(admin.ModelAdmin):
    list_display = ['project', 'date', 'amount', 'note']
    list_filter = ['date']
