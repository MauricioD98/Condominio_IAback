"""
URL configuration for reports app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    FinanceReportViewSet, SecurityReportViewSet, AmenitiesReportViewSet,
    MaintenanceReportViewSet, DashboardReportViewSet
)

router = DefaultRouter()
router.register(r'finance', FinanceReportViewSet, basename='finance-reports')
router.register(r'security', SecurityReportViewSet, basename='security-reports')
router.register(r'amenities', AmenitiesReportViewSet, basename='amenities-reports')
router.register(r'maintenance', MaintenanceReportViewSet, basename='maintenance-reports')
router.register(r'dashboard', DashboardReportViewSet, basename='dashboard-reports')

urlpatterns = [
    path('', include(router.urls)),
]