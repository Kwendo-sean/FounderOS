from django.urls import path
from . import views

urlpatterns = [
    path('', views.ProjectListView.as_view(), name='project-list'),
    path('new/', views.ProjectCreateView.as_view(), name='project-create'),
    path('<int:pk>/', views.ProjectDetailView.as_view(), name='project-detail'),
    path('<int:pk>/edit/', views.ProjectUpdateView.as_view(), name='project-update'),
    path('<int:pk>/delete/', views.ProjectDeleteView.as_view(), name='project-delete'),
    path('<int:project_pk>/milestones/new/', views.MilestoneCreateView.as_view(), name='milestone-create'),
    path('<int:project_pk>/revenue/new/', views.RevenueLogCreateView.as_view(), name='revenue-create'),
    path('tasks/', views.TaskListView.as_view(), name='task-list'),
    path('tasks/new/', views.TaskCreateView.as_view(), name='task-create'),
    path('tasks/<int:pk>/edit/', views.TaskUpdateView.as_view(), name='task-update'),
    path('tasks/<int:pk>/delete/', views.TaskDeleteView.as_view(), name='task-delete'),
    path('tasks/<int:pk>/toggle/', views.TaskToggleView.as_view(), name='task-toggle'),
]
