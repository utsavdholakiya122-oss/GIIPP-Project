from django import forms
from django.contrib.auth import password_validation
from django.contrib.auth.forms import AuthenticationForm
from django.db import transaction

from .models import User, CandidateProfile, PartnerProfile

CANDIDATE_REQUIRED = ("full_name", "programme", "university")
PARTNER_REQUIRED = ("company_name", "contact_person")


class RegisterForm(forms.Form):
    """One registration form for both user types; `role` decides what is validated and saved."""

    role = forms.ChoiceField(
        choices=[(User.Role.CANDIDATE, "Master's candidate"), (User.Role.PARTNER, "Industry partner")],
        widget=forms.RadioSelect,
        error_messages={"required": "Please choose how you are registering."},
    )

    # --- candidate fields ---
    full_name = forms.CharField(max_length=150, required=False, label="Full name")
    programme = forms.CharField(max_length=150, required=False, label="Master's programme",
                                widget=forms.TextInput(attrs={"placeholder": "e.g. Master of Information Technology"}))
    university = forms.CharField(max_length=150, required=False, label="University / institution")
    skills = forms.CharField(required=False, label="Areas of expertise and skills",
                             widget=forms.Textarea(attrs={"rows": 3, "placeholder": "e.g. Python, Django, data analysis, machine learning"}))

    # --- industry partner fields ---
    organisation_type = forms.ChoiceField(choices=PartnerProfile.OrgType.choices, required=False, label="Organisation type")
    company_name = forms.CharField(max_length=150, required=False, label="Organisation name")
    contact_person = forms.CharField(max_length=150, required=False, label="Contact person")
    job_title = forms.CharField(max_length=100, required=False, label="Job title")
    industry = forms.CharField(max_length=100, required=False, label="Industry / sector")
    phone = forms.CharField(max_length=30, required=False, label="Phone number")
    website = forms.URLField(required=False, label="Organisation website",
                             widget=forms.URLInput(attrs={"placeholder": "https://"}))

    # --- account fields ---
    email = forms.EmailField(label="Email address")
    password1 = forms.CharField(label="Password", strip=False, widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}))
    password2 = forms.CharField(label="Confirm password", strip=False, widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}))
    accept_terms = forms.BooleanField(
        label="I agree to the privacy and data protection policy and understand how my information is used on GIIPP.",
        error_messages={"required": "You must accept the privacy and data protection policy to register."},
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # marks fields the browser should require for each role (toggled by JavaScript)
        for name in CANDIDATE_REQUIRED:
            self.fields[name].widget.attrs["data-role-required"] = "candidate"
        for name in PARTNER_REQUIRED:
            self.fields[name].widget.attrs["data-role-required"] = "partner"

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists() or User.objects.filter(username__iexact=email).exists():
            raise forms.ValidationError("An account with this email address already exists. Please log in instead.")
        return email

    def clean(self):
        cleaned = super().clean()
        role = cleaned.get("role")
        required = CANDIDATE_REQUIRED if role == User.Role.CANDIDATE else PARTNER_REQUIRED if role == User.Role.PARTNER else ()
        for name in required:
            if not cleaned.get(name, "").strip():
                self.add_error(name, "This field is required.")

        p1, p2 = cleaned.get("password1"), cleaned.get("password2")
        if p1 and p2 and p1 != p2:
            self.add_error("password2", "The two passwords do not match.")
        elif p1:
            try:
                password_validation.validate_password(p1, User(username=cleaned.get("email", ""), email=cleaned.get("email", "")))
            except forms.ValidationError as exc:
                self.add_error("password1", exc)
        return cleaned

    @transaction.atomic
    def save(self):
        d = self.cleaned_data
        user = User.objects.create_user(
            username=d["email"], email=d["email"], password=d["password1"], role=d["role"],
        )
        if d["role"] == User.Role.CANDIDATE:
            CandidateProfile.objects.create(
                user=user, full_name=d["full_name"].strip(), programme=d["programme"].strip(),
                university=d["university"].strip(), skills=d["skills"].strip(),
            )
        else:
            PartnerProfile.objects.create(
                user=user, organisation_type=d["organisation_type"] or PartnerProfile.OrgType.COMPANY,
                company_name=d["company_name"].strip(), contact_person=d["contact_person"].strip(),
                job_title=d["job_title"].strip(), industry=d["industry"].strip(),
                phone=d["phone"].strip(), website=d["website"],
            )
        return user


class LoginForm(AuthenticationForm):
    username = forms.CharField(label="Email address", widget=forms.TextInput(attrs={"autofocus": True, "autocomplete": "username"}))
    password = forms.CharField(label="Password", strip=False, widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}))

    error_messages = {
        "invalid_login": "Incorrect email or password. Please check your details and try again.",
        "inactive": "This account is inactive. Please contact the GIIPP administrator.",
    }

    def clean_username(self):
        value = self.cleaned_data["username"].strip()
        return value.lower() if "@" in value else value