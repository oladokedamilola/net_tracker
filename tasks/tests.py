from django.test import TestCase
from django.contrib.auth import get_user_model
from technicians.models import Technician
from sites.models import Site
from .models import Task
from datetime import date

User = get_user_model()


class TaskModelTest(TestCase):
    def setUp(self):
        self.manager = User.objects.create_user(
            email="manager@example.com",
            password="password123",
            role="manager"
        )
        self.tech_user = User.objects.create_user(
            email="tech@example.com",
            password="password123",
            role="technician"
        )
        self.technician = Technician.objects.create(
            user=self.tech_user,
            technician_id="T-001",
            contact_number="08012345678"
        )
        self.site = Site.objects.create(
            site_name="Alpha Site",
            site_code="AS001",
            region="north",
            location="Abuja"
        )
        self.task = Task.objects.create(
            site=self.site,
            technician=self.technician,
            title="Optimize Antenna",
            description="Adjust antenna tilt for better 4G coverage",
            status="pending",
            priority="high",
            due_date=date.today()
        )

    def test_task_str(self):
        self.assertIn("Optimize Antenna", str(self.task))
        self.assertIn("AS001", str(self.task))

    def test_task_assigned_correctly(self):
        self.assertEqual(self.task.technician.technician_id, "T-001")