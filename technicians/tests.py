from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Technician

User = get_user_model()


class TechnicianModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="tech@example.com",
            password="password123",
            role="technician"
        )
        self.tech = Technician.objects.create(
            user=self.user,
            technician_id="T-001",
            contact_number="08012345678",
            specialty="Radio Optimization"
        )

    def test_technician_str(self):
        self.assertEqual(str(self.tech), f"{self.user.get_full_name()} ({self.tech.technician_id})")

    def test_technician_linked_to_user(self):
        self.assertEqual(self.tech.user.email, "tech@example.com")