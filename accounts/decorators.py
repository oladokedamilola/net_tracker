# accounts/decorators.py
from django.shortcuts import redirect
from functools import wraps
from django.contrib import messages

def manager_required(view_func):
    """
    Decorator to allow access only to users with role 'manager' and verified accounts.
    Redirects unverified users to verification pages with appropriate messages,
    and unauthorized users to 'dashboard_redirect'.
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        # Not logged in → go to login
        if not request.user.is_authenticated:
            messages.warning(request, "⚠️ Please log in to access this page.")
            return redirect("login")

        # Email not verified → go to verify_email_notice
        if not getattr(request.user, "is_email_verified", False):
            messages.warning(request, "⚠️ You must verify your email before accessing this page.")
            return redirect("verify_email_notice")

        # Identity not verified → go to verify_identity
        if not getattr(request.user, "is_identity_verified", False):
            messages.warning(request, "⚠️ You must verify your identity before accessing this page.")
            return redirect("verify_identity")

        # Not a manager → go to dashboard redirect
        if request.user.role != "manager":
            messages.error(request, "❌ You do not have permission to access this page.")
            return redirect("dashboard_redirect")

        return view_func(request, *args, **kwargs)

    return _wrapped_view
