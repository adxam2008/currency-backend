"""
URL configuration for config project.
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework import permissions

urlpatterns = [
    # Admin panel
    path('admin/', admin.site.urls),
    
    # API endpoints
    path('api/', include('apps.currencies.urls')),
    path('api/auth/', include('apps.accounts.urls')),
]