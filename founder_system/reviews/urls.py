from django.urls import path
from . import views

urlpatterns = [
    path('', views.WeeklyReviewListView.as_view(), name='review-list'),
    path('new/', views.WeeklyReviewCreateView.as_view(), name='review-create'),
    path('<int:pk>/', views.WeeklyReviewDetailView.as_view(), name='review-detail'),
    path('<int:pk>/edit/', views.WeeklyReviewUpdateView.as_view(), name='review-update'),
]
