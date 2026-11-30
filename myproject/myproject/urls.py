"""
myproject/urls.py – Root URL configuration for PatientCare MRCMS
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# Custom error handlers
handler404 = 'myapp.views.custom_404'
handler500 = 'myapp.views.custom_500'

urlpatterns = [
    path('admin/', admin.site.urls),
    # Delegate all other URLs to myapp
    path('', include('myapp.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
