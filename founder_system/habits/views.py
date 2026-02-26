from django.views.generic import ListView, CreateView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.utils import timezone
from django.shortcuts import redirect
from .models import HabitLog
from .forms import HabitLogForm
from datetime import timedelta


class HabitListView(LoginRequiredMixin, ListView):
    model = HabitLog
    template_name = 'habits/list.html'
    context_object_name = 'logs'
    paginate_by = 30

    def get_queryset(self):
        return HabitLog.objects.filter(user=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        today = timezone.now().date()
        try:
            ctx['today_log'] = HabitLog.objects.get(user=self.request.user, date=today)
        except HabitLog.DoesNotExist:
            ctx['today_log'] = None
        ctx['gym_streak'] = HabitLog.get_streak(self.request.user, 'gym')
        ctx['reading_streak'] = HabitLog.get_streak(self.request.user, 'reading')
        ctx['deep_work_streak'] = HabitLog.get_deep_work_streak(self.request.user)
        ctx['form'] = HabitLogForm()
        # Weight trend last 14 days
        ctx['weight_logs'] = HabitLog.objects.filter(
            user=self.request.user,
            date__gte=today - timedelta(days=14),
            weight__isnull=False
        ).order_by('date')
        return ctx


class HabitLogCreateView(LoginRequiredMixin, CreateView):
    model = HabitLog
    form_class = HabitLogForm
    template_name = 'habits/form.html'
    success_url = reverse_lazy('habit-list')

    def form_valid(self, form):
        form.instance.user = self.request.user
        # Prevent duplicate for same date
        date = form.cleaned_data['date']
        existing = HabitLog.objects.filter(user=self.request.user, date=date).first()
        if existing:
            return redirect(reverse_lazy('habit-update', kwargs={'pk': existing.pk}))
        return super().form_valid(form)


class HabitLogUpdateView(LoginRequiredMixin, UpdateView):
    model = HabitLog
    form_class = HabitLogForm
    template_name = 'habits/form.html'
    success_url = reverse_lazy('habit-list')

    def get_queryset(self):
        return HabitLog.objects.filter(user=self.request.user)


class TodayHabitView(LoginRequiredMixin, CreateView):
    """Shortcut to log/edit today's habits."""
    model = HabitLog
    form_class = HabitLogForm
    template_name = 'habits/today.html'
    success_url = reverse_lazy('habit-list')

    def get(self, request, *args, **kwargs):
        today = timezone.now().date()
        existing = HabitLog.objects.filter(user=request.user, date=today).first()
        if existing:
            return redirect(reverse_lazy('habit-update', kwargs={'pk': existing.pk}))
        return super().get(request, *args, **kwargs)

    def get_initial(self):
        return {'date': timezone.now().date()}

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)
