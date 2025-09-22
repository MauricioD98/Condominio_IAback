"""
Views for security app.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import (
    Visitor, AccessAuthorization, AccessEvent, 
    SecurityGuard, SecurityIncident
)
from .serializers import (
    VisitorSerializer, AccessAuthorizationSerializer, AccessEventSerializer,
    SecurityGuardSerializer, SecurityIncidentSerializer
)
from accounts.permissions import IsAdminUser


class VisitorViewSet(viewsets.ModelViewSet):
    """ViewSet for managing visitors."""
    
    queryset = Visitor.objects.all()
    serializer_class = VisitorSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['is_blacklisted', 'document_type']
    search_fields = ['first_name', 'last_name', 'document_number', 'phone', 'email']
    ordering_fields = ['first_name', 'last_name', 'created_at']
    ordering = ['last_name', 'first_name']
    
    def create(self, request, *args, **kwargs):
        import logging
        logger = logging.getLogger(__name__)
        
        logger.info(f'VisitorViewSet.create called with data: {request.data}')
        logger.info(f'User: {request.user}')
        logger.info(f'Content-Type: {request.content_type}')
        
        try:
            return super().create(request, *args, **kwargs)
        except Exception as e:
            logger.error(f'Error in VisitorViewSet.create: {e}')
            logger.error(f'Request data: {request.data}')
            raise


class AccessAuthorizationViewSet(viewsets.ModelViewSet):
    """ViewSet for managing access authorizations."""
    
    queryset = AccessAuthorization.objects.select_related(
        'visitor', 'unit', 'authorized_by'
    ).all()
    serializer_class = AccessAuthorizationSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'unit', 'authorized_by']
    search_fields = ['visitor__first_name', 'visitor__last_name', 'unit__code', 'purpose']
    ordering_fields = ['start_date', 'end_date', 'created_at']
    ordering = ['-created_at']
    
    def create(self, request, *args, **kwargs):
        import logging
        logger = logging.getLogger(__name__)
        
        logger.info(f'AccessAuthorizationViewSet.create called with data: {request.data}')
        logger.info(f'User: {request.user}')
        
        try:
            return super().create(request, *args, **kwargs)
        except Exception as e:
            logger.error(f'Error in AccessAuthorizationViewSet.create: {e}')
            logger.error(f'Request data: {request.data}')
            raise
    
    def perform_create(self, serializer):
        import logging
        logger = logging.getLogger(__name__)
        
        logger.info(f'AccessAuthorizationViewSet.perform_create called')
        logger.info(f'User: {self.request.user}')
        
        # Establecer el authorized_by automáticamente
        serializer.save(authorized_by=self.request.user)


class AccessEventViewSet(viewsets.ModelViewSet):
    """ViewSet for managing access events."""
    
    queryset = AccessEvent.objects.select_related(
        'visitor', 'authorization__visitor', 'authorization__unit', 'processed_by'
    ).all()
    serializer_class = AccessEventSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['event_type', 'detection_type', 'camera_location']
    search_fields = ['visitor__first_name', 'visitor__last_name', 'camera_location', 'notes']
    ordering_fields = ['timestamp', 'confidence_score']
    ordering = ['-timestamp']
    
    def create(self, request, *args, **kwargs):
        import logging
        logger = logging.getLogger(__name__)
        
        logger.info(f'AccessEventViewSet.create called with data: {request.data}')
        logger.info(f'User: {request.user}')
        
        try:
            return super().create(request, *args, **kwargs)
        except Exception as e:
            logger.error(f'Error in AccessEventViewSet.create: {e}')
            logger.error(f'Request data: {request.data}')
            raise
    
    def perform_create(self, serializer):
        import logging
        logger = logging.getLogger(__name__)
        
        logger.info(f'AccessEventViewSet.perform_create called')
        logger.info(f'User: {self.request.user}')
        
        # Establecer el processed_by automáticamente
        serializer.save(processed_by=self.request.user)


class SecurityGuardViewSet(viewsets.ModelViewSet):
    """ViewSet for managing security guards."""
    
    queryset = SecurityGuard.objects.select_related('user').all()
    serializer_class = SecurityGuardSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['is_active', 'shift_start', 'shift_end']
    search_fields = ['user__first_name', 'user__last_name', 'employee_id']
    ordering_fields = ['employee_id', 'created_at']
    ordering = ['employee_id']


class SecurityIncidentViewSet(viewsets.ModelViewSet):
    """ViewSet for managing security incidents."""
    
    queryset = SecurityIncident.objects.select_related(
        'reported_by', 'assigned_to'
    ).all()
    serializer_class = SecurityIncidentSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['incident_type', 'severity', 'status', 'reported_by', 'assigned_to']
    search_fields = ['description', 'location', 'reported_by__first_name']
    ordering_fields = ['incident_date', 'severity', 'created_at']
    ordering = ['-incident_date']
    
    def create(self, request, *args, **kwargs):
        import logging
        logger = logging.getLogger(__name__)
        
        logger.info(f'SecurityIncidentViewSet.create called with data: {request.data}')
        logger.info(f'User: {request.user}')
        
        try:
            return super().create(request, *args, **kwargs)
        except Exception as e:
            logger.error(f'Error in SecurityIncidentViewSet.create: {e}')
            logger.error(f'Request data: {request.data}')
            raise
    
    def perform_create(self, serializer):
        import logging
        logger = logging.getLogger(__name__)
        
        logger.info(f'SecurityIncidentViewSet.perform_create called')
        logger.info(f'User: {self.request.user}')
        
        # Establecer el reported_by automáticamente
        serializer.save(reported_by=self.request.user)