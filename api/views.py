"""
Healthcare API Views

This module contains the view classes for the Healthcare API.
It includes views for user authentication, patient management,
doctor management, and patient-doctor relationships.
"""

from rest_framework import viewsets, permissions, generics
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth.models import User
from django.db.models import QuerySet

from .models import Patient, Doctor, PatientDoctorMapping
from .serializers import (
    UserSerializer,
    PatientSerializer,
    DoctorSerializer,
    PatientDoctorMappingSerializer
)


class RegisterView(generics.CreateAPIView):
    """
    API View for user registration.
    Allows new users to create an account.
    """
    queryset = User.objects.all()
    permission_classes = (permissions.AllowAny,)
    serializer_class = UserSerializer


class PatientViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing patient records.
    Provides CRUD operations for patient data.
    """
    serializer_class = PatientSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self) -> QuerySet:
        """
        Returns queryset of patients belonging to the authenticated user.
        """
        return Patient.objects.filter(user=self.request.user)

    def perform_create(self, serializer: PatientSerializer) -> None:
        """
        Associates the patient with the authenticated user during creation.
        
        Args:
            serializer: The patient serializer instance
        """
        serializer.save(user=self.request.user)

class DoctorViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing doctor records.
    Provides CRUD operations for doctor data.
    """
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    permission_classes = [IsAuthenticated]

class PatientDoctorMappingViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing patient-doctor relationships.
    Handles the mapping between patients and their assigned doctors.
    """
    serializer_class = PatientDoctorMappingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self) -> QuerySet:
        """
        Returns filtered queryset based on patient_id if provided in query parameters.
        
        Returns:
            QuerySet: Filtered patient-doctor mappings
        """
        base_queryset = PatientDoctorMapping.objects.select_related('patient', 'doctor')
        patient_id = self.request.query_params.get('patient_id')
        
        if patient_id:
            return base_queryset.filter(
                patient_id=patient_id,
                patient__user=self.request.user
            )
        return base_queryset.filter(patient__user=self.request.user)
