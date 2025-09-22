from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from sites.models import Site
from technicians.models import Technician
from tasks.models import Task
from faults.models import Fault
from datetime import date

User = get_user_model()


class ReportsViewTest(TestCase):
    def setUp(self):
        self.manager = User.objects.create_user(
            email="manager@example.com",
            password="password123",
            role="manager"
        )
        self.client.login(email="manager@example.com", password="password123")

        self.tech_user = User.objects.create_user(
            email="tech@example.com", password="password123", role="technician"
        )
        self.technician = Technician.objects.create(user=self.tech_user, technician_id="T100")
        self.site = Site.objects.create(site_name="Gamma", site_code="GM001", region="south", location="Lagos")
        self.task = Task.objects.create(site=self.site, technician=self.technician, title="Optimization", due_date=date.today())
        self.fault = Fault.objects.create(task=self.task, description="Weak signal")

    def test_dashboard_view(self):
        response = self.client.get(reverse("reports_dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "total_tasks")

    def test_export_tasks_csv(self):
        response = self.client.get(reverse("export_tasks_csv"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("Optimization", response.content.decode())