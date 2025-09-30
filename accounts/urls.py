from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("login/", views.login_view, name="login"),
    path("otp-verify/", views.otp_verify, name="otp_verify"),
    path("logout/", views.logout_view, name="logout"),
]
