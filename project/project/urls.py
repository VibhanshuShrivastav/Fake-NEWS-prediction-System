from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect

urlpatterns = [
    path('admin/', admin.site.urls),

    # Redirect root URL to login page
    path('', lambda request: redirect('login')),

    # Django built-in login/logout
    path('accounts/', include('django.contrib.auth.urls')),

    # Your app URLs
    path('', include('news.urls')),
]