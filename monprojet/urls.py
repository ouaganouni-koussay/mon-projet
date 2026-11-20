from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "Cabinet médical"
admin.site.site_title = "Administration du cabinet"
admin.site.index_title = "Gestion du cabinet médical"

urlpatterns = [
    path("", include("AppointmentApp.urls")),
    path("admin/", admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
