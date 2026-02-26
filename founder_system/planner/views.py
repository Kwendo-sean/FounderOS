from django.views.generic import FormView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils import timezone
from projects.models import Task
from .forms import PlannerForm


class PlannerView(LoginRequiredMixin, FormView):
    template_name = 'planner/planner.html'
    form_class = PlannerForm

    def form_valid(self, form):
        available_hours = form.cleaned_data['available_hours']
        suggested = self._suggest_tasks(self.request.user, available_hours)
        return self.render_to_response(self.get_context_data(
            form=form,
            suggested_tasks=suggested,
            available_hours=available_hours,
            total_effort=sum(float(t.effort_hours) for t in suggested),
        ))

    def _suggest_tasks(self, user, available_hours):
        today = timezone.now().date()
        # Get all incomplete tasks for this user
        tasks = Task.objects.filter(
            project__user=user,
            completed=False
        ).select_related('project')

        # Score each task: priority_weight * 3 + urgency_score
        def score(task):
            return task.priority_weight * 3 + task.urgency_score

        sorted_tasks = sorted(tasks, key=score, reverse=True)

        selected = []
        hours_left = float(available_hours)
        for task in sorted_tasks:
            effort = float(task.effort_hours)
            if effort <= hours_left:
                selected.append(task)
                hours_left -= effort
            if hours_left <= 0:
                break
        return selected
