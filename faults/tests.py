from django.test import TestCase
from django.contrib.auth import get_user_model
from technicians.models import Technician
from sites.models import Site
from tasks.models import Task
from .models import Fault
from datetime import date

User = get_user_model()


class FaultModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="tech@example.com", password="pass123", role="technician"
        )
        self.technician = Technician.objects.create(user=self.user, technician_id="T001")
        self.site = Site.objects.create(
            site_name="Beta Site", site_code="BS001", region="north", location="Kano"
        )
        self.task = Task.objects.create(
            site=self.site,
            technician=self.technician,
            title="Drive Test",
            description="Check coverage",
            due_date=date.today(),
        )
        self.fault = Fault.objects.create(
            task=self.task,
            description="Fiber cut detected",
            status="open"
        )

    def test_fault_str(self):
        self.assertIn("Fiber cut", self.fault.description)
        self.assertIn("open", self.fault.__str__())