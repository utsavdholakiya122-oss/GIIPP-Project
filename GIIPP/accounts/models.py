from django.contrib.auth.models import AbstractUser
from django.db import models
from django.urls import reverse


class User(AbstractUser):
    """Single login table for every GIIPP user. `role` decides the home page."""

    class Role(models.TextChoices):
        CANDIDATE = "candidate", "Master's Candidate"
        PARTNER = "partner", "Industry Partner"
        ADMIN = "admin", "System Administrator"

    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=Role.choices, blank=True)

    def save(self, *args, **kwargs):
        # Administrators are created by the superuser (createsuperuser / admin site)
        if self.is_superuser and not self.role:
            self.role = self.Role.ADMIN
        super().save(*args, **kwargs)

    @property
    def is_candidate(self):
        return self.role == self.Role.CANDIDATE

    @property
    def is_partner(self):
        return self.role == self.Role.PARTNER

    def home_url(self):
        """Where this user lands after login (based on the role stored in the database)."""
        if self.is_candidate:
            return reverse("candidate_dashboard")
        if self.is_partner:
            return reverse("partner_candidate_search")
        if self.is_staff or self.role == self.Role.ADMIN:
            return reverse("admin:index")
        return reverse("home")


class CandidateProfile(models.Model):
    class Status(models.TextChoices):
        SEEKING = "seeking", "Seeking Internship Placement"
        IN_PROGRESS = "in_progress", "Internship in Progress"

    class Visibility(models.TextChoices):
        PUBLIC = "public", "Public (Graduate Talent Showcase)"
        PARTNERS = "partners", "Registered industry partners only"
        HIDDEN = "hidden", "Hidden"

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="candidate_profile")
    full_name = models.CharField(max_length=150)
    programme = models.CharField(max_length=150)
    university = models.CharField(max_length=150)
    skills = models.TextField(blank=True, help_text="Areas of expertise and skills")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SEEKING)
    visibility = models.CharField(max_length=20, choices=Visibility.choices, default=Visibility.PARTNERS)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.full_name


class PartnerProfile(models.Model):
    class OrgType(models.TextChoices):
        COMPANY = "company", "Company / Corporation"
        STARTUP = "startup", "Start-up / SME"
        GOVERNMENT = "government", "Government / Public sector"
        NONPROFIT = "nonprofit", "Non-profit / NGO"
        PROFESSIONAL = "professional", "Independent professional"

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="partner_profile")
    organisation_type = models.CharField(max_length=20, choices=OrgType.choices, default=OrgType.COMPANY)
    company_name = models.CharField(max_length=150)
    contact_person = models.CharField(max_length=150)
    job_title = models.CharField(max_length=100, blank=True)
    industry = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=30, blank=True)
    website = models.URLField(blank=True)
    is_verified = models.BooleanField(default=False, help_text="Set by an administrator after checking the organisation")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.company_name