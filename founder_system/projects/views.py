from django.views.generic import TemplateView, ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.utils import timezone
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views import View
import json
from datetime import timedelta
from .models import Project, Task, Milestone, RevenueLog
from .forms import ProjectForm, TaskForm, MilestoneForm, RevenueLogForm
from habits.models import HabitLog


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        today = timezone.now().date()
        week_start = today - timedelta(days=today.weekday())
        week_end = week_start + timedelta(days=6)

        # Today's tasks
        ctx['todays_tasks'] = Task.objects.filter(
            project__user=user, due_date=today, completed=False
        ).select_related('project')[:10]

        # Active high-priority projects
        ctx['priority_projects'] = Project.objects.filter(
            user=user, status='Active', priority_score__gte=8
        )[:5]

        # Upcoming deadlines (next 7 days)
        ctx['upcoming_deadlines'] = Task.objects.filter(
            project__user=user,
            due_date__range=[today, today + timedelta(days=7)],
            completed=False
        ).select_related('project').order_by('due_date')[:8]

        # Habit streaks
        logs = HabitLog.objects.filter(user=user).order_by('-date')[:30]
        ctx['gym_streak'] = self._calc_streak(logs, 'gym')
        ctx['reading_streak'] = self._calc_streak(logs, 'reading')
        ctx['deep_work_streak'] = self._calc_deep_work_streak(logs)
        ctx['distraction_free_streak'] = self._calc_distraction_free_streak(logs)

        # Weekly progress
        week_tasks = Task.objects.filter(project__user=user, due_date__range=[week_start, week_end])
        total_week = week_tasks.count()
        completed_week = week_tasks.filter(completed=True).count()
        ctx['weekly_progress'] = int((completed_week / total_week) * 100) if total_week else 0
        ctx['weekly_completed'] = completed_week
        ctx['weekly_total'] = total_week

        # Revenue snapshot
        active_projects = Project.objects.filter(user=user, status='Active')
        ctx['total_revenue_goal'] = sum(p.monthly_revenue_goal for p in active_projects)
        ctx['total_current_revenue'] = sum(p.current_revenue for p in active_projects)
        ctx['revenue_projects'] = active_projects[:5]
        ctx['today'] = today

        return ctx

    def _calc_streak(self, logs, field):
        streak = 0
        today = timezone.now().date()
        check_date = today
        log_map = {l.date: l for l in logs}
        while True:
            log = log_map.get(check_date)
            if log and getattr(log, field):
                streak += 1
                check_date -= timedelta(days=1)
            else:
                break
        return streak

    def _calc_deep_work_streak(self, logs):
        streak = 0
        check_date = timezone.now().date()
        log_map = {l.date: l for l in logs}
        while True:
            log = log_map.get(check_date)
            if log and log.deep_work_hours >= 4:
                streak += 1
                check_date -= timedelta(days=1)
            else:
                break
        return streak

    def _calc_distraction_free_streak(self, logs):
        streak = 0
        check_date = timezone.now().date()
        log_map = {l.date: l for l in logs}
        while True:
            log = log_map.get(check_date)
            if log and log.gym and log.reading and log.deep_work_hours >= 4:
                streak += 1
                check_date -= timedelta(days=1)
            else:
                break
        return streak


class ProjectListView(LoginRequiredMixin, ListView):
    model = Project
    template_name = 'projects/list.html'
    context_object_name = 'projects'

    def get_queryset(self):
        qs = Project.objects.filter(user=self.request.user)
        status = self.request.GET.get('status')
        category = self.request.GET.get('category')
        if status:
            qs = qs.filter(status=status)
        if category:
            qs = qs.filter(category=category)
        return qs


class ProjectDetailView(LoginRequiredMixin, DetailView):
    model = Project
    template_name = 'projects/detail.html'

    def get_queryset(self):
        return Project.objects.filter(user=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['task_form'] = TaskForm(initial={'project': self.object})
        ctx['milestone_form'] = MilestoneForm()
        ctx['revenue_form'] = RevenueLogForm()
        ctx['tasks'] = self.object.tasks.all()
        ctx['milestones'] = self.object.milestones.all()
        ctx['revenue_logs'] = self.object.revenue_logs.all()[:10]
        return ctx


class ProjectCreateView(LoginRequiredMixin, CreateView):
    model = Project
    form_class = ProjectForm
    template_name = 'projects/form.html'
    success_url = reverse_lazy('project-list')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class ProjectUpdateView(LoginRequiredMixin, UpdateView):
    model = Project
    form_class = ProjectForm
    template_name = 'projects/form.html'

    def get_queryset(self):
        return Project.objects.filter(user=self.request.user)

    def get_success_url(self):
        return reverse_lazy('project-detail', kwargs={'pk': self.object.pk})


class ProjectDeleteView(LoginRequiredMixin, DeleteView):
    model = Project
    template_name = 'projects/confirm_delete.html'
    success_url = reverse_lazy('project-list')

    def get_queryset(self):
        return Project.objects.filter(user=self.request.user)


class TaskListView(LoginRequiredMixin, ListView):
    model = Task
    template_name = 'tasks/list.html'
    context_object_name = 'tasks'

    def get_queryset(self):
        qs = Task.objects.filter(project__user=self.request.user).select_related('project')
        priority = self.request.GET.get('priority')
        completed = self.request.GET.get('completed')
        project_id = self.request.GET.get('project')
        sort = self.request.GET.get('sort', '-created_at')
        if priority:
            qs = qs.filter(priority=priority)
        if completed is not None and completed != '':
            qs = qs.filter(completed=(completed == '1'))
        if project_id:
            qs = qs.filter(project_id=project_id)
        allowed_sorts = ['due_date', '-due_date', 'priority', '-priority', 'created_at', '-created_at', 'effort_hours']
        if sort in allowed_sorts:
            qs = qs.order_by(sort)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['projects'] = Project.objects.filter(user=self.request.user)
        ctx['form'] = TaskForm()
        ctx['form'].fields['project'].queryset = ctx['projects']
        return ctx


class TaskCreateView(LoginRequiredMixin, CreateView):
    model = Task
    form_class = TaskForm
    template_name = 'tasks/form.html'
    success_url = reverse_lazy('task-list')

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields['project'].queryset = Project.objects.filter(user=self.request.user)
        return form


class TaskUpdateView(LoginRequiredMixin, UpdateView):
    model = Task
    form_class = TaskForm
    template_name = 'tasks/form.html'
    success_url = reverse_lazy('task-list')

    def get_queryset(self):
        return Task.objects.filter(project__user=self.request.user)

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields['project'].queryset = Project.objects.filter(user=self.request.user)
        return form


class TaskDeleteView(LoginRequiredMixin, DeleteView):
    model = Task
    template_name = 'tasks/confirm_delete.html'
    success_url = reverse_lazy('task-list')

    def get_queryset(self):
        return Task.objects.filter(project__user=self.request.user)


class TaskToggleView(LoginRequiredMixin, View):
    def post(self, request, pk):
        task = get_object_or_404(Task, pk=pk, project__user=request.user)
        task.completed = not task.completed
        task.save()
        return JsonResponse({'completed': task.completed, 'id': task.pk})


class MilestoneCreateView(LoginRequiredMixin, CreateView):
    model = Milestone
    form_class = MilestoneForm
    template_name = 'projects/milestone_form.html'

    def get_success_url(self):
        return reverse_lazy('project-detail', kwargs={'pk': self.kwargs['project_pk']})

    def form_valid(self, form):
        project = get_object_or_404(Project, pk=self.kwargs['project_pk'], user=self.request.user)
        form.instance.project = project
        return super().form_valid(form)


class RevenueLogCreateView(LoginRequiredMixin, CreateView):
    model = RevenueLog
    form_class = RevenueLogForm
    template_name = 'projects/revenue_form.html'

    def get_success_url(self):
        return reverse_lazy('project-detail', kwargs={'pk': self.kwargs['project_pk']})

    def form_valid(self, form):
        project = get_object_or_404(Project, pk=self.kwargs['project_pk'], user=self.request.user)
        form.instance.project = project
        # Update current revenue
        project.current_revenue += form.instance.amount
        project.save()
        return super().form_valid(form)
