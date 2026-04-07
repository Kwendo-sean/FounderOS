from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from projects.views import DashboardView
from founder_system.selene_views import SeleneRefreshView, SeleneCalendarView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', DashboardView.as_view(), name='dashboard'),
    path('login/', auth_views.LoginView.as_view(template_name='auth/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('projects/', include('projects.urls')),
    path('habits/', include('habits.urls')),
    path('reviews/', include('reviews.urls')),
    path('planner/', include('planner.urls')),
    # Selene API
    path('selene/refresh/', SeleneRefreshView.as_view(), name='selene-refresh'),
    path('selene/calendar/', SeleneCalendarView.as_view(), name='selene-calendar'),
]
