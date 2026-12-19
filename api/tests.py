from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Doctor, Patient, PatientDoctorMapping


class HealthcareApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='patient-owner',
            email='owner@example.com',
            password='StrongPass123!',
        )
        self.other_user = User.objects.create_user(
            username='other-owner',
            email='other@example.com',
            password='StrongPass123!',
        )
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}'
        )

    def test_registration_is_public_and_creates_user(self):
        self.client.credentials()
        response = self.client.post(
            reverse('register'),
            {
                'username': 'new-user',
                'email': 'new@example.com',
                'password': 'StrongPass123!',
            },
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username='new-user').exists())

    def test_patient_list_only_contains_owned_patients(self):
        owned = Patient.objects.create(
            user=self.user,
            name='Owned Patient',
            age=30,
            gender='Female',
            contact='123',
            address='Test address',
        )
        Patient.objects.create(
            user=self.other_user,
            name='Other Patient',
            age=40,
            gender='Male',
            contact='456',
            address='Other address',
        )

        response = self.client.get(reverse('patient-list'))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([item['id'] for item in response.data], [owned.id])

    def test_patient_create_assigns_authenticated_user(self):
        response = self.client.post(
            reverse('patient-list'),
            {
                'name': 'New Patient',
                'age': 29,
                'gender': 'Female',
                'contact': '5551234',
                'address': '123 Main Street',
                'medical_history': '',
            },
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        patient = Patient.objects.get(id=response.data['id'])
        self.assertEqual(patient.user, self.user)

    def test_patient_rejects_invalid_age(self):
        response = self.client.post(
            reverse('patient-list'),
            {
                'name': 'Invalid Patient',
                'age': 151,
                'gender': 'Male',
                'contact': '5551234',
                'address': '123 Main Street',
            },
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_mapping_cannot_use_another_users_patient(self):
        doctor = Doctor.objects.create(
            name='Doctor',
            specialization='General',
            contact='5559999',
            email='doctor@example.com',
        )
        other_patient = Patient.objects.create(
            user=self.other_user,
            name='Other Patient',
            age=40,
            gender='Male',
            contact='456',
            address='Other address',
        )

        response = self.client.post(
            reverse('mapping-list'),
            {'patient': other_patient.id, 'doctor': doctor.id},
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(PatientDoctorMapping.objects.exists())
