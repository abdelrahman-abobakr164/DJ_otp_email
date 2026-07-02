from django.contrib.auth import authenticate, login, logout
from django.shortcuts import render, redirect
from django_otp.plugins.otp_email.models import EmailDevice
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django_otp.util import random_number_token

User = get_user_model()


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user:
            request.session["temp_user_id"] = user.id
            device, created = EmailDevice.objects.get_or_create(user=user, name="default")
            token = random_number_token(length=6)
            device.token = token
            device.save()
            send_mail(
                subject="Your OTP Code",
                message=f"Your one-time password is: {token}",
                from_email="no-reply@example.com",
                recipient_list=[user.email],
                fail_silently=False,
            )
            return redirect("otp_verify")
    return render(request, "login.html")


def otp_verify(request):
    user_id = request.session.get("temp_user_id")
    if not user_id:
        return redirect("login")

    user = User.objects.get(id=user_id)
    device = EmailDevice.objects.get(user=user, name="default")

    if request.method == "POST":
        token = request.POST.get("otp")
        if token == device.token:
            login(request, user)
            del request.session["temp_user_id"]
            device.token = None
            device.save()
            return redirect("home")
    return render(request, "otp_verify.html")


@login_required
def home(request):
    return render(request, "home.html", {"user": request.user})


def logout_view(request):
    logout(request)
    return redirect("login")
