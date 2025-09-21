"""
Serializers for security app.
"""
from rest_framework import serializers
from .models import (
    Visitor, AccessAuthorization, AccessEvent, 
    SecurityGuard, SecurityIncident
)


class VisitorSerializer(serializers.ModelSerializer):
    """Serializer for Visitor model."""
    
    class Meta:
        model = Visitor
        fields = [
            'id', 'first_name', 'last_name', 'document_type', 'document_number',
            'phone', 'email', 'photo', 'is_blacklisted', 'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class AccessAuthorizationSerializer(serializers.ModelSerializer):
    """Serializer for AccessAuthorization model."""
    
    visitor_name = serializers.CharField(source='visitor.first_name', read_only=True)
    unit_code = serializers.CharField(source='unit.code', read_only=True)
    authorized_by_name = serializers.CharField(source='authorized_by.get_full_name', read_only=True)
    
    class Meta:
        model = AccessAuthorization
        fields = [
            'id', 'visitor', 'visitor_name', 'unit', 'unit_code', 'authorized_by',
            'authorized_by_name', 'purpose', 'start_date', 'end_date', 'status',
            'max_visitors', 'notes', 'created_at'
        ]
        read_only_fields = ['created_at']


class AccessEventSerializer(serializers.ModelSerializer):
    """Serializer for AccessEvent model."""
    
    visitor_name = serializers.CharField(source='visitor.first_name', read_only=True)
    processed_by_name = serializers.CharField(source='processed_by.get_full_name', read_only=True)
    
    class Meta:
        model = AccessEvent
        fields = [
            'id', 'visitor', 'visitor_name', 'authorization', 'event_type',
            'detection_type', 'timestamp', 'camera_location', 'confidence_score',
            'notes', 'processed_by', 'processed_by_name'
        ]


class SecurityGuardSerializer(serializers.ModelSerializer):
    """Serializer for SecurityGuard model."""
    
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    
    class Meta:
        model = SecurityGuard
        fields = [
            'id', 'user', 'user_name', 'user_email', 'employee_id',
            'shift_start', 'shift_end', 'is_active', 'created_at'
        ]
        read_only_fields = ['created_at']


class SecurityIncidentSerializer(serializers.ModelSerializer):
    """Serializer for SecurityIncident model."""
    
    reported_by_name = serializers.CharField(source='reported_by.get_full_name', read_only=True)
    assigned_to_name = serializers.CharField(source='assigned_to.get_full_name', read_only=True)
    
    class Meta:
        model = SecurityIncident
        fields = [
            'id', 'incident_type', 'severity', 'description', 'location',
            'incident_date', 'reported_by', 'reported_by_name', 'assigned_to',
            'assigned_to_name', 'status', 'resolution_notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']