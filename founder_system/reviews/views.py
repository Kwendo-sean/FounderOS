from django.views.generic import ListView, CreateView, UpdateView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from .models import WeeklyReview
from .forms import WeeklyReviewForm


class WeeklyReviewListView(LoginRequiredMixin, ListView):
    model = WeeklyReview
    template_name = 'reviews/list.html'
    context_object_name = 'reviews'

    def get_queryset(self):
        return WeeklyReview.objects.filter(user=self.request.user)


class WeeklyReviewDetailView(LoginRequiredMixin, DetailView):
    model = WeeklyReview
    template_name = 'reviews/detail.html'

    def get_queryset(self):
        return WeeklyReview.objects.filter(user=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['summary'] = self.object.get_weekly_summary()
        return ctx


class WeeklyReviewCreateView(LoginRequiredMixin, CreateView):
    model = WeeklyReview
    form_class = WeeklyReviewForm
    template_name = 'reviews/form.html'
    success_url = reverse_lazy('review-list')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class WeeklyReviewUpdateView(LoginRequiredMixin, UpdateView):
    model = WeeklyReview
    form_class = WeeklyReviewForm
    template_name = 'reviews/form.html'
    success_url = reverse_lazy('review-list')

    def get_queryset(self):
        return WeeklyReview.objects.filter(user=self.request.user)
