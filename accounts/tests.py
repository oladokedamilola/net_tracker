from django.test import TestCase
from django.urls import reverse
from .models import User, NINRecord, BVNRecord, IdentityVerification
from datetime import date


class AccountsVerificationTests(TestCase):

    def setUp(self):
        # Create simulated NIN and BVN records
        NINRecord.objects.create(
            nin='11122233344',
            first_name='Alice',
            middle_name='M',
            last_name='Okoro',
            date_of_birth=date(1990, 1, 1)
        )
        BVNRecord.objects.create(
            bvn='1234567890',
            first_name='Bob',
            middle_name='K',
            last_name='Eze',
            date_of_birth=date(1985, 6, 15)
        )

    def test_registration_and_nin_verification_success(self):
        # Register user
        reg_data = {
            'username': 'aliceuser',
            'email': 'alice@example.com',
            'first_name': 'Alice',
            'last_name': 'Okoro',
            'date_of_birth': '1990-01-01',
            'role': 'technician',
            'password1': 'ComplexPass123',
            'password2': 'ComplexPass123',
        }
        resp = self.client.post(reverse('accounts:register'), reg_data)
        self.assertEqual(resp.status_code, 302)  # redirected to login

        # Login
        login_data = {'username': 'aliceuser', 'password': 'ComplexPass123'}
        resp = self.client.post(reverse('accounts:login'), login_data)
        self.assertEqual(resp.status_code, 302)

        # Access verify page
        resp = self.client.get(reverse('accounts:verify_identity'))
        self.assertEqual(resp.status_code, 200)

        # Submit NIN verification
        verify_data = {'id_type': 'nin', 'id_value': '11122233344'}
        resp = self.client.post(reverse('accounts:verify_identity'), verify_data)
        # After successful verification should redirect to dashboard-redirect
        self.assertEqual(resp.status_code, 302)

        # Check user is marked verified
        user = User.objects.get(username='aliceuser')
        self.assertTrue(user.is_verified)

        # IdentityVerification record exists and is verified
        iv = IdentityVerification.objects.filter(user=user, id_type='nin', id_value='11122233344').first()
        self.assertIsNotNone(iv)
        self.assertTrue(iv.verified)

    def test_bvn_verification_fail_mismatch(self):
        # Register user Bob but with a different DOB -> should fail
        reg_data = {
            'username': 'bobuser',
            'email': 'bob@example.com',
            'first_name': 'Bob',
            'last_name': 'Eze',
            'date_of_birth': '1980-01-01',  # mismatch (actual BVN has 1985-06-15)
            'role': 'technician',
            'password1': 'ComplexPass123',
            'password2': 'ComplexPass123',
        }
        resp = self.client.post(reverse('accounts:register'), reg_data)
        self.assertEqual(resp.status_code, 302)

        # login
        self.client.post(reverse('accounts:login'), {'username': 'bobuser', 'password': 'ComplexPass123'})

        # attempt BVN verification with the known BVN but DOB mismatch -> should fail
        resp = self.client.post(reverse('accounts:verify_identity'), {'id_type': 'bvn', 'id_value': '1234567890'})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Verification failed')