from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "OmniCrops"
admin.site.site_title = "OmniCrops"
admin.site.index_title = "Photos, answers and messages"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("i18n/", include("django.conf.urls.i18n")),
    path("", include("diagnosis.urls")),
]

handler404 = "diagnosis.views.not_found"
handler500 = "diagnosis.views.server_error"
