from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.core.mail import send_mail
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import LoginForm, RegisterForm
from .models import User


def _send_welcome_email(user):
    """Email notification (SRS section 7). Printed in the terminal while EMAIL_BACKEND is 'console'."""
    if user.is_candidate:
        name = user.candidate_profile.full_name
        next_step = "Complete your profile and upload your CV so industry partners can find you."
    else:
        name = user.partner_profile.contact_person
        next_step = "You can now search graduate candidates and send interview invitations."
    try:
        send_mail(
            subject="Welcome to GIIPP",
            message=f"Hello {name},\n\nYour GIIPP account has been created.\n{next_step}\n\nGIIPP Administrator",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
        )
    except Exception:  # a mail problem must never block registration
        pass


def register_view(request):
    if request.user.is_authenticated:
        return redirect(request.user.home_url())

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            _send_welcome_email(user)
            messages.success(request, "Your account has been created. Welcome to GIIPP!")
            return redirect(user.home_url())
    else:
        initial_role = request.GET.get("role")
        initial = {"role": initial_role} if initial_role in (User.Role.CANDIDATE, User.Role.PARTNER) else {}
        form = RegisterForm(initial=initial)

    return render(request, "accounts/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect(request.user.home_url())

    form = LoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        login(request, user)
        next_url = request.POST.get("next") or request.GET.get("next")
        if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
            return redirect(next_url)
        return redirect(user.home_url())  # role read from the database

    return render(request, "accounts/login.html", {"form": form, "next": request.GET.get("next", "")})


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("home")