# accounts/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # 🔐 Registration
    path("register/manager/", views.register_manager, name="register_manager"),
    path("register/technician/", views.register_technician, name="register_technician"),

    # 🔑 Authentication
    path("login/", views.custom_login, name="login"),
    path("logout/", views.custom_logout, name="logout"),

    # 🪪 Identity Verification
    path("verify/", views.verify_identity, name="verify_identity"),
    
    # 📧 Email Verification
    # 1️⃣ Direct verification via link
    path("verify-email/", views.verify_email, name="verify_email"),
    # 2️⃣ Notice page (randomized: link or token)
    path("verify-email-notice/", views.verify_email_notice, name="verify_email_notice"),

    # 🔄 Password Reset
    path("password-reset/", views.password_reset_request, name="password_reset_request"),
    path("reset-password/<str:token>/", views.password_reset_confirm, name="password_reset_confirm"),

    # 📌 Dashboards & Redirects
    path("dashboard-redirect/", views.dashboard_redirect, name="dashboard_redirect"),
    path("dashboard/manager/", views.manager_dashboard, name="manager_dashboard"),
    path("dashboard/technician/", views.technician_dashboard, name="technician_dashboard"),

    # 📝 Profile
    path("profile/edit/", views.edit_profile, name="edit_profile"),
]
