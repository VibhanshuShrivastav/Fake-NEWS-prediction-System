from django.urls import path
from . import views

urlpatterns = [
    path('home/', views.home, name='home'),
    path('history/', views.history, name='history'),
    path('dashboard/', views.dashboard, name='dashboard'),
]