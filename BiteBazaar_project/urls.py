# BiteBazaar_project/urls.py — Root URL configuration
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),       # Django admin panel
    path("", include("bitebazaar.urls")),  # All BiteBazaar app URLs
]
