from django.urls import path
from . import views

urlpatterns = [
    path('', views.HabitListView.as_view(), name='habit-list'),
    path('today/', views.TodayHabitView.as_view(), name='habit-today'),
    path('new/', views.HabitLogCreateView.as_view(), name='habit-create'),
    path('<int:pk>/edit/', views.HabitLogUpdateView.as_view(), name='habit-update'),
]
