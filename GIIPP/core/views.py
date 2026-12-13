from django.shortcuts import render

from accounts.decorators import role_required
from accounts.models import User


def home(request):
    return render(request, 'core/home.html')


@role_required(User.Role.CANDIDATE)
def candidate_dashboard(request):
    return render(request, 'core/candidate_dashboard.html')


@role_required(User.Role.CANDIDATE)
def candidate_profile(request):
    return render(request, 'core/candidate_profile.html')


@role_required(User.Role.PARTNER)
def partner_candidate_search(request):
    return render(request, 'core/partner_candidate_search.html')


@role_required(User.Role.PARTNER)
def partner_candidate_profile(request):
    return render(request, 'core/partner_candidate_profile.html')