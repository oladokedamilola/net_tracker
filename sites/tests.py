from django.test import TestCase
from .models import Site


class SiteModelTest(TestCase):
    def setUp(self):
        self.site = Site.objects.create(
            site_name="Test Site",
            site_code="TS001",
            region="north",
            location="Abuja",
            latitude=9.0765,
            longitude=7.3986
        )

    def test_site_str(self):
        self.assertEqual(str(self.site), "Test Site (TS001)")

    def test_region_choice(self):
        self.assertEqual(self.site.region, "north")