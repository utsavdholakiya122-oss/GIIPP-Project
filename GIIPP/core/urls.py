from django.urls import path
from . import views


urlpatterns = [
    path('', views.home, name='home'),
    path('candidate/dashboard/', views.candidate_dashboard, name='candidate_dashboard'),
    path('candidate/profile/', views.candidate_profile, name='candidate_profile'),
    path('partner/candidate-search/', views.partner_candidate_search, name='partner_candidate_search'),
    path('partner/candidate/', views.partner_candidate_profile, name='partner_candidate_profile'),
]