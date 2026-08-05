from django.urls import include, path

urlpatterns = [
    path("api/", include("apps.accounts.urls")),
    path("api/", include("apps.business.urls")),
    path("api/admin/", include("apps.access.urls")),
]
