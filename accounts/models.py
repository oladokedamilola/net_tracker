# accounts/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from django.conf import settings
from datetime import timedelta


class User(AbstractUser):
    ROLE_MANAGER = 'manager'
    ROLE_TECH = 'technician'
    ROLE_CHOICES = [
        (ROLE_MANAGER, 'Manager'),
        (ROLE_TECH, 'Technician'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    
    # ---- Verification flags ----
    is_email_verified = models.BooleanField(default=False)      # Email verification
    is_identity_verified = models.BooleanField(default=False)   # Identity verification (KYC or ID check)
    
    date_of_birth = models.DateField(null=True, blank=True)
    
    profile_image = models.ImageField(
        upload_to="profile_images/",
        blank=True,
        null=True,
        default="profile_images/default.png"
    )

    # ---- Make email unique ----
    email = models.EmailField(unique=True)  # ✅ required for login

    # Email verification fields
    email_verification_token = models.CharField(max_length=128, blank=True, null=True)
    email_verification_expiry = models.DateTimeField(blank=True, null=True)

    # ---- Important for email login ----
    USERNAME_FIELD = 'email'  # use email for authentication
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']  # username still required by AbstractUser

    last_verification_sent = models.DateTimeField(blank=True, null=True)
    verification_rate_limit_expiry = models.DateTimeField(blank=True, null=True)
    verification_request_count = models.IntegerField(default=0)

    def can_resend_verification(self) -> bool:
        """
        Check if the user can request another verification email:
        - Deny if in cooldown
        - Allow if under 3 requests in the past hour
        """
        now = timezone.now()

        # Hard cooldown
        if self.verification_rate_limit_expiry and now < self.verification_rate_limit_expiry:
            return False

        # Allow if fewer than 3 attempts in this window
        if self.verification_request_count < 3:
            # Enforce at least 1 minute spacing
            if self.last_verification_sent and (now - self.last_verification_sent).total_seconds() < 60:
                return False
            return True

        # If 3 attempts already used, enter cooldown
        return False

    def mark_verification_sent(self):
        """
        Record a verification email attempt:
        - Increments request count
        - If 3 attempts reached, set cooldown
        """
        now = timezone.now()

        # If cooldown expired, reset tracking
        if self.verification_rate_limit_expiry and now >= self.verification_rate_limit_expiry:
            self.verification_request_count = 0
            self.verification_rate_limit_expiry = None

        self.last_verification_sent = now
        self.verification_request_count += 1

        # Enforce cooldown after 3rd request
        if self.verification_request_count >= 3:
            self.verification_rate_limit_expiry = now + timedelta(hours=1)
            self.verification_request_count = 0  # reset for next window

        self.save(update_fields=[
            "last_verification_sent",
            "verification_request_count",
            "verification_rate_limit_expiry",
        ])
        
    def __str__(self):
        name = self.get_full_name() or self.username
        return f"{name} ({self.role})"


    
class PasswordResetToken(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    token = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    used = models.BooleanField(default=False)
    
    def is_expired(self):
        return timezone.now() > self.created_at + timedelta(hours=settings.PASSWORD_RESET_TOKEN_EXPIRY_HOURS)


class PasswordResetAttempt(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        indexes = [
            models.Index(fields=["user", "created_at"]),
        ]
    
    @staticmethod
    def recent_attempts(user, minutes=30):
        """
        Count attempts in the last `minutes` minutes.
        """
        cutoff = timezone.now() - timedelta(minutes=minutes)
        return PasswordResetAttempt.objects.filter(user=user, created_at__gte=cutoff).count()


class ManagerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="manager_profile")
    company_name = models.CharField(max_length=255, blank=True, null=True)
    position = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"ManagerProfile: {self.user}"



from django.utils import timezone
from django.db import models


class IdentityVerification(models.Model):
    ID_TYPE_NIN = 'nin'
    ID_TYPE_BVN = 'bvn'
    ID_TYPE_CHOICES = [
        (ID_TYPE_NIN, 'NIN'),
        (ID_TYPE_BVN, 'BVN'),
    ]

    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='verifications')
    id_type = models.CharField(max_length=10, choices=ID_TYPE_CHOICES)
    id_value = models.CharField(max_length=100)
    verified = models.BooleanField(default=False)
    verified_at = models.DateTimeField(null=True, blank=True)
    attempts = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = (('user', 'id_type', 'id_value'),)

    def mark_verified(self):
        """Mark this verification as successful and update user."""
        if not self.verified:
            self.verified = True
            self.verified_at = timezone.now()
            self.save(update_fields=["verified", "verified_at"])

        if not self.user.is_identity_verified:
            self.user.is_identity_verified = True
            self.user.save(update_fields=["is_identity_verified"])

    def __str__(self):
        return f"{self.user.username} - {self.id_type.upper()} ({'VERIFIED' if self.verified else 'PENDING'})"


class NINRecord(models.Model):
    nin = models.CharField(max_length=100, unique=True)
    first_name = models.CharField(max_length=150)
    middle_name = models.CharField(max_length=150, blank=True)
    last_name = models.CharField(max_length=150)
    date_of_birth = models.DateField()

    def __str__(self):
        return f"NIN: {self.nin} - {self.first_name} {self.last_name}"


class BVNRecord(models.Model):
    bvn = models.CharField(max_length=100, unique=True)
    first_name = models.CharField(max_length=150)
    middle_name = models.CharField(max_length=150, blank=True)
    last_name = models.CharField(max_length=150)
    date_of_birth = models.DateField()

    def __str__(self):
        return f"BVN: {self.bvn} - {self.first_name} {self.last_name}"
