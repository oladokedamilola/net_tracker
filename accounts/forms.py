# accounts/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User, IdentityVerification
from django.utils.translation import gettext_lazy as _
from .models import IdentityVerification, ManagerProfile
from technicians.models import Technician

from django.contrib.auth import get_user_model
User = get_user_model()


class BootstrapFormMixin:
    """Apply Bootstrap styles to all fields."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for _, field in self.fields.items():
            widget = field.widget
            if isinstance(widget, (forms.Select, forms.SelectMultiple)):
                widget.attrs.update({"class": "form-select"})
            elif isinstance(widget, (forms.CheckboxInput, forms.RadioSelect)):
                widget.attrs.update({"class": "form-check-input"})
            else:
                widget.attrs.update({"class": "form-control"})



class UserRegistrationForm(BootstrapFormMixin, UserCreationForm):
    email = forms.EmailField(required=True)
    date_of_birth = forms.DateField(
        required=True,
        widget=forms.DateInput(attrs={"type": "date"}),
        help_text=_("Provide your date of birth (YYYY-MM-DD).")
    )
    first_name = forms.CharField(required=True)
    last_name = forms.CharField(required=True)

    class Meta:
        model = User
        fields = ("email", "first_name", "last_name", "date_of_birth", "password1", "password2")

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("A user with that email already exists.")
        return email

    def save(self, commit=True):
        """
        Save user with username = email to satisfy AbstractUser requirements.
        """
        user = super().save(commit=False)
        user.username = self.cleaned_data["email"]  # Use email as username

        if commit:
            user.save()
        return user


class LoginForm(BootstrapFormMixin, AuthenticationForm):
    username = forms.CharField(
        label="Email",
        widget=forms.TextInput(attrs={
            "placeholder": "Email",
            "class": "form-control",
            "autofocus": True,
        })
    )
    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={
            "placeholder": "Password",
            "class": "form-control",
        })
    )

    def confirm_login_allowed(self, user):
        """
        Override AuthenticationForm's default behavior.
        Allow login even if email isn't verified,
        but raise ValidationError if user is inactive.
        """
        if not user.is_active:
            raise forms.ValidationError(
                "This account is inactive.",
                code='inactive',
            )
        # Do NOT block login for unverified email here.




class VerificationForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = IdentityVerification
        fields = ('id_type', 'id_value')
        widgets = {
            "id_type": forms.Select(attrs={"class": "form-select"}),
            "id_value": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter your 11-digit ID"
            }),
        }

    def clean(self):
        cleaned = super().clean()
        id_value = cleaned.get('id_value')
        id_type = cleaned.get('id_type')

        if id_type and id_value:
            if not id_value.isdigit():
                raise forms.ValidationError(_('Identification value must contain digits only.'))

            if len(id_value) != 11:
                raise forms.ValidationError(_(f'{id_type.upper()} must be exactly 11 digits in this simulation.'))

        return cleaned


    
    
class BaseProfileForm(BootstrapFormMixin, forms.ModelForm):
    """Shared fields for both managers and technicians (comes from User model)."""
    first_name = forms.CharField(required=True)
    last_name = forms.CharField(required=True)
    profile_image = forms.ImageField(required=False)

    class Meta:
        model = User
        fields = ["first_name", "last_name", "profile_image"]


class ManagerProfileForm(BaseProfileForm):
    class Meta(BaseProfileForm.Meta):
        model = ManagerProfile
        fields = BaseProfileForm.Meta.fields + ["company_name", "position"]

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        if self.user:
            # Pre-fill user fields
            self.fields["first_name"].initial = self.user.first_name
            self.fields["last_name"].initial = self.user.last_name
            self.fields["profile_image"].initial = self.user.profile_image

    def save(self, commit=True):
        profile = super().save(commit=False)
        if self.user:
            self.user.first_name = self.cleaned_data["first_name"]
            self.user.last_name = self.cleaned_data["last_name"]
            if "profile_image" in self.cleaned_data and self.cleaned_data["profile_image"]:
                self.user.profile_image = self.cleaned_data["profile_image"]
            if commit:
                self.user.save()
                profile.user = self.user
                profile.save()
        return profile


class TechnicianProfileForm(BaseProfileForm):
    class Meta(BaseProfileForm.Meta):
        model = Technician
        fields = BaseProfileForm.Meta.fields + ["technician_id", "contact_number", "address", "specialty"]

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        if self.user:
            self.fields["first_name"].initial = self.user.first_name
            self.fields["last_name"].initial = self.user.last_name
            self.fields["profile_image"].initial = self.user.profile_image

    def save(self, commit=True):
        profile = super().save(commit=False)
        if self.user:
            self.user.first_name = self.cleaned_data["first_name"]
            self.user.last_name = self.cleaned_data["last_name"]
            if "profile_image" in self.cleaned_data and self.cleaned_data["profile_image"]:
                self.user.profile_image = self.cleaned_data["profile_image"]
            if commit:
                self.user.save()
                profile.user = self.user
                profile.save()
        return profile
    
from django.contrib.auth.forms import SetPasswordForm
from .models import User

class PasswordResetRequestForm(forms.Form):
    email = forms.EmailField(label="Email", widget=forms.EmailInput(attrs={"placeholder": "Enter your email"}))

from django.contrib.auth.forms import SetPasswordForm

class PasswordResetForm(SetPasswordForm):
    """
    Standard Django SetPasswordForm with Bootstrap + IDs for JS validation.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Style and configure "New Password"
        self.fields["new_password1"].widget.attrs.update({
            "id": "id_password1",
            "class": "form-control",
            "placeholder": "Enter new password",
        })

        # Style and configure "Confirm Password"
        self.fields["new_password2"].widget.attrs.update({
            "id": "id_password2",
            "class": "form-control",
            "placeholder": "Confirm new password",
        })