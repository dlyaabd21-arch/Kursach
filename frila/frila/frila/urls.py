from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # Django admin - меняем путь на /django-admin/
    path('django-admin/', admin.site.urls),

    # Твои маршруты
    path('', include('frilaapp.urls')),
]