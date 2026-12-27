from django.contrib.auth import views as auth
from django.urls import path

from . import api, views

urlpatterns = [
    path("", views.home, name="home"),
    path("check/", views.check, name="check"),
    path("checks/<uuid:pk>/", views.batch, name="batch"),
    path("result/<uuid:pk>/", views.result, name="result"),
    path("result/<uuid:pk>/parts/", views.parts, name="parts"),
    path("result/<uuid:pk>/share/", views.share, name="share"),
    path("result/<uuid:pk>/feedback/", views.feedback, name="feedback"),
    path("result/<uuid:pk>/delete/", views.delete, name="delete"),
    path("photo/<uuid:pk>/", views.photo, name="photo"),
    path("photo/<uuid:pk>/parts/", views.photo, {"kind": "parts"}, name="photo_parts"),
    path("history/", views.history, name="history"),
    path("history/clear/", views.history_clear, name="history_clear"),
    path("history/omnicrops_history.csv", views.history_csv, name="history_csv"),
    path("library/", views.library, name="library"),
    path("library/<slug:slug>/", views.library_item, name="library_item"),
    path("research/", views.research, name="research"),
    path("developers/", views.developers, name="developers"),
    path("contact/", views.contact, name="contact"),
    path("privacy/", views.privacy, name="privacy"),
    path("insights/", views.insights, name="insights"),
    path("account/signup/", views.signup, name="signup"),
    path("account/login/", auth.LoginView.as_view(template_name="account/login.html", redirect_authenticated_user=True), name="login"),
    path("account/logout/", auth.LogoutView.as_view(), name="logout"),
    path("account/password/", auth.PasswordChangeView.as_view(template_name="account/password.html", success_url="/history/"), name="password_change"),
    path("manifest.webmanifest", views.manifest, name="manifest"),
    path("api/v1/predict/", api.predict, name="api_predict"),
    path("api/v1/classes/", api.classes, name="api_classes"),
    path("api/v1/health/", api.health, name="api_health"),
]
