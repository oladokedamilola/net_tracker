# accounts/views.py
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import IntegrityError, transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.utils import timezone

from .forms import (
    UserRegistrationForm,
    VerificationForm,
    LoginForm,
    PasswordResetRequestForm,
    PasswordResetForm,
    TechnicianProfileForm,
    ManagerProfileForm,
)
from .models import (
    User,
    IdentityVerification,
    NINRecord,
    BVNRecord,
    PasswordResetAttempt,
    PasswordResetToken,
)
from .utils import (
    send_verification_email,
    verify_email_token,
    generate_password_reset_token,
    send_password_reset_email,
    time_sensitive_greeting,
)

# ----------------------------
# 🔐 Registration Views
# ----------------------------

def register_manager(request):
    if request.user.is_authenticated:
        return redirect("dashboard_redirect")

    """Register a new Manager account with email verification."""
    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        try:
            if form.is_valid():
                with transaction.atomic():
                    user = form.save(commit=False)
                    user.role = User.ROLE_MANAGER
                    user.is_email_verified = False
                    user.save()
                    send_verification_email(user, request)
                    login(request, user)
                    messages.success(request, "✅ Welcome! Please check your email to verify your account.")
                    return redirect("dashboard_redirect")
            else:
                messages.error(request, "❌ Please correct the errors below.")
        except IntegrityError:
            messages.error(request, "⚠️ A user with this email already exists.")
        except Exception as e:
            messages.error(request, f"⚠️ Unexpected error: {str(e)}")
    else:
        form = UserRegistrationForm()
    return render(request, "auth/register_manager.html", {"form": form})


def register_technician(request):
    if request.user.is_authenticated:
        return redirect("dashboard_redirect")

    """Register a new Technician account with email verification."""
    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        try:
            if form.is_valid():
                with transaction.atomic():
                    user = form.save(commit=False)
                    user.role = User.ROLE_TECH
                    user.is_email_verified = False
                    user.save()
                    send_verification_email(user, request)
                    login(request, user)
                    messages.success(request, "✅ Welcome! Please check your email to verify your account.")
                    return redirect("dashboard_redirect")
            else:
                messages.error(request, "❌ Please correct the errors below.")
        except IntegrityError:
            messages.error(request, "⚠️ A user with this email already exists.")
        except Exception as e:
            messages.error(request, f"⚠️ Unexpected error: {str(e)}")
    else:
        form = UserRegistrationForm()
    return render(request, "auth/register_technician.html", {"form": form})


# ----------------------------
# ✉ Email Verification
# ----------------------------
import random
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect
from datetime import timedelta
from .utils import send_verification_email, verify_email_token
from django.conf import settings

RATE_LIMIT_MINUTES = 1  # allow 1 resend per minute

@login_required
def verify_email_notice(request):
    """
    Email verification page:
    - Sends verification email immediately on first visit
    - Resend works with 1-minute spacing, max 3 times/hour
    - On 4th attempt → 1-hour cooldown (separate page)
    - Maintains chosen method (link/token)
    """
    try:
        user = request.user

        if user.is_email_verified:
            messages.success(request, "✅ Your email is already verified.")
            return redirect("dashboard_redirect")

        # --- Hard cooldown check ---
        if user.verification_rate_limit_expiry and user.verification_rate_limit_expiry > timezone.now():
            remaining = (user.verification_rate_limit_expiry - timezone.now()).total_seconds()
            if remaining > 60:  # treat as hard cooldown
                return render(request, "auth/verification_cooldown.html", {
                    "user": user,
                })

        # --- Determine or initialize method ---
        method = request.session.get("email_verification_method")
        if not method:
            method = send_verification_email(user, request)
            if not method:
                messages.error(request, "⚠️ Could not send verification email. Please try again later.")
                return redirect("dashboard_redirect")
            request.session["email_verification_method"] = method

        token_for_display = user.email_verification_token
        verification_link = None

        # --- Handle RESEND ---
        if request.method == "POST" and "resend" in request.POST:
            if not user.can_resend_verification():
                return render(request, "auth/verification_cooldown.html", {"user": user})
            sent_method = send_verification_email(user, request, method=method)
            if sent_method:
                messages.success(request, f"📧 A new verification {sent_method} has been sent to your email.")
                if settings.DEBUG:
                    if sent_method == "link":
                        dev_link = request.build_absolute_uri(
                            reverse("verify_email") + f"?token={user.email_verification_token}&email={user.email}"
                        )
                        messages.info(request, f"[DEV] Link: {dev_link}")
                    else:
                        messages.info(request, f"[DEV] Token: {user.email_verification_token}")
            else:
                return render(request, "auth/verification_cooldown.html", {"user": user})

        # --- Handle TOKEN SUBMISSION ---
        elif request.method == "POST" and method == "token":
            submitted_token = request.POST.get("token", "").strip()
            if not submitted_token:
                messages.error(request, "❌ Please enter the token sent to your email.")
            elif verify_email_token(submitted_token, user.email):
                messages.success(request, "✅ Your email has been verified successfully!")
                request.session.pop("email_verification_method", None)
                return redirect("dashboard_redirect")
            else:
                messages.error(request, "❌ Invalid or expired token. Please try again.")

        # --- For debug: show verification link ---
        if method == "link" and token_for_display:
            verification_link = request.build_absolute_uri(
                reverse("verify_email") + f"?token={token_for_display}&email={user.email}"
            )

        # --- Soft cooldown (frontend timer) ---
        countdown_seconds = 60  # default spacing
        if user.verification_rate_limit_expiry and user.verification_rate_limit_expiry > timezone.now():
            remaining = (user.verification_rate_limit_expiry - timezone.now()).total_seconds()
            countdown_seconds = int(min(remaining, 60))

        return render(request, "auth/verify_email.html", {
            "user": user,
            "method": method,
            "token_for_display": token_for_display if method == "token" else None,
            "verification_link": verification_link if method == "link" else None,
            "countdown_seconds": countdown_seconds,
            "show_resend": True,
        })

    except Exception as e:
        print(f"⚠️ Exception in verify_email_notice: {str(e)}")
        messages.error(request, f"⚠️ An unexpected error occurred: {str(e)}")
        return redirect("dashboard_redirect")



def verify_email(request):
    """
    Verify the user email via direct token link: /verify-email/?token=...&email=...
    """
    token = request.GET.get("token")
    email = request.GET.get("email")

    if not token or not email:
        messages.error(request, "❌ Invalid verification link.")
        return redirect("login")

    if verify_email_token(token, email):
        messages.success(request, "✅ Your email has been verified successfully!")
    else:
        messages.error(request, "❌ Verification failed or token expired.")

    return redirect("login")


# ----------------------------
# 🔄 Password Reset Views
# ----------------------------
RESET_LIMIT = 3
RESET_WINDOW_MINUTES = 30

def password_reset_request(request):
    """Request password reset (step 1)."""
    if request.method == "POST":
        form = PasswordResetRequestForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"].lower()
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                messages.error(request, "❌ Email not found.")
                return redirect("password_reset_request")
            
            # Rate limiting
            attempts = PasswordResetAttempt.recent_attempts(user, minutes=RESET_WINDOW_MINUTES)
            if attempts >= RESET_LIMIT:
                messages.error(
                    request,
                    f"⚠️ Maximum {RESET_LIMIT} reset attempts allowed in {RESET_WINDOW_MINUTES} minutes. Try later."
                )
                return redirect("password_reset_request")
            
            # Log attempt
            PasswordResetAttempt.objects.create(user=user)
            
            # Generate token
            token = generate_password_reset_token()
            PasswordResetToken.objects.create(user=user, token=token)
            
            # Send email
            send_password_reset_email(user, token)
            messages.success(
                        request,
                        "✅ If an account exists with that email, we’ve sent a password reset link. Please check your inbox."
                    )
            return redirect("login")
    else:
        form = PasswordResetRequestForm()
    
    return render(request, "auth/password_reset_request.html", {"form": form})


def password_reset_confirm(request, token):
    """Reset password using token (step 2)."""
    reset_token = get_object_or_404(PasswordResetToken, token=token, used=False)
    
    if reset_token.is_expired():
        messages.error(request, "❌ This reset link has expired.")
        return redirect("password_reset_request")
    
    if request.method == "POST":
        form = PasswordResetForm(reset_token.user, request.POST)
        if form.is_valid():
            form.save()
            reset_token.used = True
            reset_token.save()
            messages.success(request, "✅ Password reset successful. You can now log in.")
            return redirect("login")
    else:
        form = PasswordResetForm(reset_token.user)
    
    return render(request, "auth/password_reset_confirm.html", {"form": form})



# ----------------------------
# 🔑 Authentication Views
# ----------------------------
from django.contrib.auth import login as auth_login
from .forms import LoginForm 

def custom_login(request):
    """
    Function-based login view with flash messages for:
    - success
    - invalid credentials
    - unverified email (normal vs cooldown)
    """
    if request.user.is_authenticated:
        return redirect("dashboard_redirect")

    if request.method == "POST":
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()

            if not user.is_email_verified:
                auth_login(request, user)  # allow login

                # 🔑 Check for hard cooldown
                if user.verification_rate_limit_expiry and user.verification_rate_limit_expiry > timezone.now():
                    messages.error(
                        request,
                        "⏳ Your email is not verified and you’ve reached the maximum resend attempts. "
                        "Please wait until the cooldown ends before requesting another verification email."
                    )
                else:
                    messages.warning(
                        request,
                        "⚠️ Your email is not verified. Please check your inbox for the verification link "
                        "or request a new one."
                    )

                return redirect("verify_email_notice")

            # ✅ Verified user login
            auth_login(request, user)
            messages.success(request, "✅ You have logged in successfully.")
            return redirect("dashboard_redirect")

        else:
            # ❌ Invalid credentials (wrong email or password)
            messages.error(request, "❌ Invalid credentials. Please try again.")
    else:
        form = LoginForm()

    return render(request, "auth/login.html", {"form": form})




def custom_logout(request):
    """
    Custom logout view with flash message.
    """
    logout(request)
    messages.info(request, "ℹ️ You have been logged out.")
    return redirect("login")


# ----------------------------
# 📌 Dashboard & Redirection
# ----------------------------

from django.utils import timezone

@login_required
def dashboard_redirect(request):
    """
    Redirect user to the correct dashboard depending on:
    1. Email verification (normal vs cooldown)
    2. Identity verification
    3. Role
    """
    user = request.user

    # Step 1: Email verification
    if not user.is_email_verified:
        if user.verification_rate_limit_expiry and user.verification_rate_limit_expiry > timezone.now():
            messages.error(
                request,
                "⏳ Your email is not verified and you’ve reached the maximum resend attempts. "
                "Please wait until the cooldown ends before requesting another verification email."
            )
        else:
            messages.warning(
                request,
                "⚠️ Please verify your email before proceeding. "
                "Check your inbox for the verification link or request a new one."
            )
        return redirect("verify_email_notice")  # page explaining verification

    # Step 2: Identity verification
    if not user.is_identity_verified:
        messages.info(request, "ℹ️ Please complete identity verification to access the dashboard.")
        return redirect("verify_identity")

    # Step 3: Redirect to dashboard based on role
    if user.role == User.ROLE_MANAGER:
        return redirect("manager_dashboard")
    elif user.role == User.ROLE_TECH:
        return redirect("technician_dashboard")

    # Fallback
    messages.error(request, "❌ Invalid role.")
    return redirect("login")



from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import User
from .utils import time_sensitive_greeting
from tasks.models import Task
from faults.models import Fault
from technicians.models import Technician
from sites.models import Site

@login_required
def manager_dashboard(request):
    if request.user.role != User.ROLE_MANAGER:
        return redirect("dashboard_redirect")
    if not request.user.is_identity_verified:
        return redirect("verify_identity")

    total_tasks = Task.objects.count()
    open_faults = Fault.objects.filter(status='open').count()
    technician_count = Technician.objects.count()
    site_count = Site.objects.count()

    recent_faults = Fault.objects.order_by('-created_at')[:5]
    greeting = time_sensitive_greeting(request.user)

    context = {
        "greeting": greeting,
        "total_tasks": total_tasks,
        "open_faults": open_faults,
        "technician_count": technician_count,
        "site_count": site_count,
        "recent_faults": recent_faults,
    }
    return render(request, "dashboards/manager_dashboard.html", context)

@login_required
def technician_dashboard(request):
    if request.user.role != User.ROLE_TECH:
        return redirect("dashboard_redirect")
    if not request.user.is_identity_verified:
        return redirect("verify_identity")

    # Get the Technician instance for this user
    try:
        technician = request.user.technician_profile  # or .technician depending on your related_name
    except Technician.DoesNotExist:
        messages.error(request, "⚠️ Technician profile not found.")
        return redirect("dashboard_redirect")

    my_tasks = Task.objects.filter(technician=technician)
    open_tasks_count = my_tasks.filter(status__in=['pending', 'in_progress']).count()
    completed_tasks_count = my_tasks.filter(status='completed').count()
    greeting = time_sensitive_greeting(request.user)

    context = {
        "greeting": greeting,
        "open_tasks_count": open_tasks_count,
        "completed_tasks_count": completed_tasks_count,
        "my_tasks": my_tasks[:5],  # show recent 5 tasks
    }
    return render(request, "dashboards/technician_dashboard.html", context)





# ----------------------------
# 🪪 Identity Verification
# ----------------------------
@login_required
def verify_identity(request):
    """
    Verify user identity with NIN/BVN before dashboard access.
    Updates the `is_identity_verified` flag on success.
    Flashes a single generic error message if verification fails.
    """
    success = False

    if request.method == "POST":
        form = VerificationForm(request.POST)
        if form.is_valid():
            id_type = form.cleaned_data["id_type"]
            id_value = form.cleaned_data["id_value"]

            verification, _ = IdentityVerification.objects.get_or_create(
                user=request.user,
                id_type=id_type,
                id_value=id_value,
                defaults={"attempts": 0},
            )
            verification.attempts += 1
            verification.save()

            # Match against simulated DB
            record = None
            if id_type == IdentityVerification.ID_TYPE_NIN:
                record = NINRecord.objects.filter(nin=id_value).first()
            elif id_type == IdentityVerification.ID_TYPE_BVN:
                record = BVNRecord.objects.filter(bvn=id_value).first()

            # Generic failure if no record or data mismatch
            if not record:
                messages.error(request, "❌ Invalid identity data.")
            else:
                user_first = (request.user.first_name or "").strip().lower()
                user_last = (request.user.last_name or "").strip().lower()
                rec_first = (record.first_name or "").strip().lower()
                rec_last = (record.last_name or "").strip().lower()
                dob_match = request.user.date_of_birth == record.date_of_birth

                if user_first == rec_first and user_last == rec_last and dob_match:
                    verification.mark_verified()
                    request.user.is_identity_verified = True
                    request.user.save(update_fields=["is_identity_verified"])
                    success = True
                    messages.success(request, "✅ Identity verified successfully!")
                else:
                    messages.error(request, "❌ Invalid identity data.")
    else:
        form = VerificationForm()

    return render(request, "auth/verify.html", {"form": form, "success": success})


# ----------------------------
# 📝 Profile Editing
# ----------------------------

@login_required
def edit_profile(request):
    """
    Edit profile for both Manager and Technician users.
    """
    user = request.user

    if user.role == User.ROLE_MANAGER:
        profile = user.manager_profile
        form_class = ManagerProfileForm
        role_label = "Manager"
        success_msg = "✅ Manager profile updated successfully."

    elif user.role == User.ROLE_TECH:
        profile = user.technician_profile   # ✅ now comes from technicians.Technician
        form_class = TechnicianProfileForm
        role_label = "Technician"
        success_msg = "✅ Technician profile updated successfully."

    else:
        messages.error(request, "❌ Invalid role. Cannot edit profile.")
        return redirect("dashboard_redirect")

    if request.method == "POST":
        form = form_class(request.POST, request.FILES, instance=profile, user=user)
        if form.is_valid():
            form.save()
            messages.success(request, success_msg)
            return redirect("dashboard_redirect")
    else:
        form = form_class(instance=profile, user=user)

    return render(request, "auth/edit_profile.html", {
        "form": form,
        "role_label": role_label,
    })
