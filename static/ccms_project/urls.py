"""
ccms_project URL Configuration
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),          # Step 13: Admin login / admin site
    path('', include('campaigns.urls')),       # Step 3+: campaign app routes
]
