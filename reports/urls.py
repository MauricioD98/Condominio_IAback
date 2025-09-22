"""
URLs for reports app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ReportTemplateViewSet, ReportExecutionViewSet, 
    KPIViewSet, ReportFilterViewSet, ReportsViewSet
)

router = DefaultRouter()
router.register(r'templates', ReportTemplateViewSet)
router.register(r'executions', ReportExecutionViewSet)
router.register(r'kpis', KPIViewSet)
router.register(r'filters', ReportFilterViewSet)
router.register(r'reports', ReportsViewSet, basename='reports')

urlpatterns = [
    path('', include(router.urls)),
]