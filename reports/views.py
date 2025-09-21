"""
Views for reports app.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum, Count, Avg, Q
from django.utils import timezone
from datetime import datetime, timedelta

from accounts.permissions import IsAdminUser


class FinanceReportViewSet(viewsets.ViewSet):
    """ViewSet for finance reports."""
    
    permission_classes = [IsAdminUser]
    
    @action(detail=False, methods=['get'])
    def aging_debt(self, request):
        """Aging de deuda por rangos de días."""
        from finance.models import UnitCharge
        
        today = timezone.now().date()
        
        aging_data = {
            '0-30': UnitCharge.objects.filter(
                status__in=['pending', 'partial', 'overdue'],
                due_date__gte=today - timedelta(days=30)
            ).aggregate(
                count=Count('id'),
                total=Sum('amount'),
                paid=Sum('paid_amount')
            ),
            '31-60': UnitCharge.objects.filter(
                status__in=['pending', 'partial', 'overdue'],
                due_date__gte=today - timedelta(days=60),
                due_date__lt=today - timedelta(days=30)
            ).aggregate(
                count=Count('id'),
                total=Sum('amount'),
                paid=Sum('paid_amount')
            ),
            '61-90': UnitCharge.objects.filter(
                status__in=['pending', 'partial', 'overdue'],
                due_date__gte=today - timedelta(days=90),
                due_date__lt=today - timedelta(days=60)
            ).aggregate(
                count=Count('id'),
                total=Sum('amount'),
                paid=Sum('paid_amount')
            ),
            '90+': UnitCharge.objects.filter(
                status__in=['pending', 'partial', 'overdue'],
                due_date__lt=today - timedelta(days=90)
            ).aggregate(
                count=Count('id'),
                total=Sum('amount'),
                paid=Sum('paid_amount')
            ),
        }
        
        return Response(aging_data)
    
    @action(detail=False, methods=['get'])
    def collection_rate(self, request):
        """Tasa de recaudación por período."""
        from finance.models import UnitCharge, Payment
        
        period = request.query_params.get('period', 'month')
        
        if period == 'month':
            start_date = timezone.now().date().replace(day=1)
            end_date = timezone.now().date()
        elif period == 'quarter':
            quarter = (timezone.now().month - 1) // 3 + 1
            start_date = timezone.now().date().replace(month=(quarter - 1) * 3 + 1, day=1)
            end_date = timezone.now().date()
        else:  # year
            start_date = timezone.now().date().replace(month=1, day=1)
            end_date = timezone.now().date()
        
        issued = UnitCharge.objects.filter(
            created_at__date__range=[start_date, end_date]
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        collected = Payment.objects.filter(
            payment_date__date__range=[start_date, end_date]
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        collection_rate = (collected / issued * 100) if issued > 0 else 0
        
        return Response({
            'period': period,
            'start_date': start_date,
            'end_date': end_date,
            'issued': issued,
            'collected': collected,
            'collection_rate': round(collection_rate, 2)
        })
    
    @action(detail=False, methods=['get'])
    def top_debtors(self, request):
        """Top N deudores."""
        from finance.models import UnitCharge
        from units.models import Unit
        
        limit = int(request.query_params.get('limit', 10))
        
        top_debtors = UnitCharge.objects.filter(
            status__in=['pending', 'partial', 'overdue']
        ).values(
            'unit__code', 'unit__block__tower__name', 'unit__block__name'
        ).annotate(
            total_debt=Sum('amount'),
            paid_amount=Sum('paid_amount'),
            remaining=Sum('amount') - Sum('paid_amount')
        ).order_by('-remaining')[:limit]
        
        return Response(top_debtors)


class SecurityReportViewSet(viewsets.ViewSet):
    """ViewSet for security reports."""
    
    permission_classes = [IsAdminUser]
    
    @action(detail=False, methods=['get'])
    def access_statistics(self, request):
        """Estadísticas de accesos por franja horaria."""
        from security.models import AccessEvent
        
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        
        if start_date and end_date:
            events = AccessEvent.objects.filter(
                timestamp__date__range=[start_date, end_date]
            )
        else:
            events = AccessEvent.objects.filter(
                timestamp__date__gte=timezone.now().date() - timedelta(days=30)
            )
        
        hourly_stats = events.extra(
            select={'hour': 'EXTRACT(hour FROM timestamp)'}
        ).values('hour').annotate(
            total_entries=Count('id', filter=Q(event_type='entry')),
            total_exits=Count('id', filter=Q(event_type='exit')),
            total_denied=Count('id', filter=Q(event_type='denied'))
        ).order_by('hour')
        
        return Response(hourly_stats)
    
    @action(detail=False, methods=['get'])
    def incident_summary(self, request):
        """Resumen de incidentes por tipo y severidad."""
        from security.models import SecurityIncident
        
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        
        if start_date and end_date:
            incidents = SecurityIncident.objects.filter(
                incident_date__date__range=[start_date, end_date]
            )
        else:
            incidents = SecurityIncident.objects.filter(
                incident_date__date__gte=timezone.now().date() - timedelta(days=30)
            )
        
        summary = incidents.values('incident_type', 'severity').annotate(
            count=Count('id')
        ).order_by('incident_type', 'severity')
        
        return Response(summary)


class AmenitiesReportViewSet(viewsets.ViewSet):
    """ViewSet for amenities reports."""
    
    permission_classes = [IsAdminUser]
    
    @action(detail=False, methods=['get'])
    def usage_statistics(self, request):
        """Estadísticas de uso por área común."""
        from amenities.models import AmenityReservation, AmenityUsage
        
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        
        if start_date and end_date:
            reservations = AmenityReservation.objects.filter(
                reservation_date__range=[start_date, end_date]
            )
        else:
            reservations = AmenityReservation.objects.filter(
                reservation_date__gte=timezone.now().date() - timedelta(days=30)
            )
        
        usage_stats = reservations.values('amenity__name', 'amenity__amenity_type').annotate(
            total_reservations=Count('id'),
            confirmed=Count('id', filter=Q(status='confirmed')),
            cancelled=Count('id', filter=Q(status='cancelled')),
            no_show=Count('id', filter=Q(status='no_show')),
            total_revenue=Sum('total_amount'),
            paid_revenue=Sum('paid_amount')
        ).order_by('-total_reservations')
        
        return Response(usage_stats)
    
    @action(detail=False, methods=['get'])
    def occupancy_rate(self, request):
        """Tasa de ocupación por área común."""
        from amenities.models import AmenityReservation, Amenity
        
        amenity_id = request.query_params.get('amenity_id')
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        
        if not start_date or not end_date:
            return Response({'error': 'start_date and end_date are required'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        if amenity_id:
            amenities = Amenity.objects.filter(id=amenity_id)
        else:
            amenities = Amenity.objects.all()
        
        occupancy_data = []
        for amenity in amenities:
            total_hours = 0
            reserved_hours = 0
            
            # Calculate total available hours
            for schedule in amenity.schedules.filter(is_active=True):
                days_in_period = (datetime.strptime(end_date, '%Y-%m-%d') - 
                                datetime.strptime(start_date, '%Y-%m-%d')).days + 1
                weeks = days_in_period // 7
                if schedule.day_of_week < days_in_period % 7:
                    weeks += 1
                
                daily_hours = (datetime.combine(datetime.min, schedule.end_time) - 
                             datetime.combine(datetime.min, schedule.start_time)).seconds / 3600
                total_hours += weeks * daily_hours
            
            # Calculate reserved hours
            reservations = AmenityReservation.objects.filter(
                amenity=amenity,
                reservation_date__range=[start_date, end_date],
                status='confirmed'
            )
            
            for reservation in reservations:
                reserved_hours += reservation.duration_hours
            
            occupancy_rate = (reserved_hours / total_hours * 100) if total_hours > 0 else 0
            
            occupancy_data.append({
                'amenity_id': amenity.id,
                'amenity_name': amenity.name,
                'total_hours': total_hours,
                'reserved_hours': reserved_hours,
                'occupancy_rate': round(occupancy_rate, 2)
            })
        
        return Response(occupancy_data)


class MaintenanceReportViewSet(viewsets.ViewSet):
    """ViewSet for maintenance reports."""
    
    permission_classes = [IsAdminUser]
    
    @action(detail=False, methods=['get'])
    def preventive_compliance(self, request):
        """Cumplimiento de mantenimiento preventivo."""
        from maintenance.models import PreventivePlan, WorkOrder
        
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        
        if not start_date or not end_date:
            return Response({'error': 'start_date and end_date are required'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        plans = PreventivePlan.objects.filter(is_active=True)
        compliance_data = []
        
        for plan in plans:
            # Calculate expected frequency
            if plan.frequency == 'daily':
                expected_count = (datetime.strptime(end_date, '%Y-%m-%d') - 
                                datetime.strptime(start_date, '%Y-%m-%d')).days * plan.frequency_value
            elif plan.frequency == 'weekly':
                expected_count = ((datetime.strptime(end_date, '%Y-%m-%d') - 
                                 datetime.strptime(start_date, '%Y-%m-%d')).days // 7) * plan.frequency_value
            elif plan.frequency == 'monthly':
                expected_count = ((datetime.strptime(end_date, '%Y-%m-%d') - 
                                 datetime.strptime(start_date, '%Y-%m-%d')).days // 30) * plan.frequency_value
            else:  # quarterly, semi_annual, annual
                expected_count = plan.frequency_value
            
            # Count actual work orders
            actual_count = WorkOrder.objects.filter(
                preventive_plan=plan,
                created_at__date__range=[start_date, end_date],
                status__in=['completed', 'closed']
            ).count()
            
            compliance_rate = (actual_count / expected_count * 100) if expected_count > 0 else 0
            
            compliance_data.append({
                'plan_id': plan.id,
                'plan_name': plan.name,
                'asset_name': plan.asset.name,
                'frequency': plan.frequency,
                'expected_count': expected_count,
                'actual_count': actual_count,
                'compliance_rate': round(compliance_rate, 2)
            })
        
        return Response(compliance_data)
    
    @action(detail=False, methods=['get'])
    def cost_analysis(self, request):
        """Análisis de costos por activo y proveedor."""
        from maintenance.models import WorkOrderCost, Asset, Supplier
        
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        
        if start_date and end_date:
            costs = WorkOrderCost.objects.filter(
                created_at__date__range=[start_date, end_date]
            )
        else:
            costs = WorkOrderCost.objects.filter(
                created_at__date__gte=timezone.now().date() - timedelta(days=30)
            )
        
        # Cost by asset
        asset_costs = costs.values('work_order__asset__name').annotate(
            total_cost=Sum('total_amount'),
            count=Count('id')
        ).order_by('-total_cost')
        
        # Cost by supplier
        supplier_costs = costs.values('supplier__name').annotate(
            total_cost=Sum('total_amount'),
            count=Count('id')
        ).order_by('-total_cost')
        
        # Cost by type
        type_costs = costs.values('cost_type').annotate(
            total_cost=Sum('total_amount'),
            count=Count('id')
        ).order_by('-total_cost')
        
        return Response({
            'by_asset': asset_costs,
            'by_supplier': supplier_costs,
            'by_type': type_costs
        })


class DashboardReportViewSet(viewsets.ViewSet):
    """ViewSet for dashboard reports."""
    
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def overview(self, request):
        """Resumen general del dashboard."""
        from accounts.models import User
        from units.models import Unit
        from finance.models import UnitCharge, Payment
        from notices.models import Notice
        from security.models import AccessEvent, SecurityIncident
        from amenities.models import AmenityReservation
        from maintenance.models import WorkOrder
        
        # Basic counts
        total_users = User.objects.count()
        total_units = Unit.objects.count()
        occupied_units = Unit.objects.filter(status='ocupada').count()
        
        # Financial data
        pending_charges = UnitCharge.objects.filter(status__in=['pending', 'partial', 'overdue']).count()
        total_pending_amount = UnitCharge.objects.filter(
            status__in=['pending', 'partial', 'overdue']
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        # Recent activity
        recent_notices = Notice.objects.filter(
            created_at__gte=timezone.now() - timedelta(days=7)
        ).count()
        
        recent_access_events = AccessEvent.objects.filter(
            timestamp__gte=timezone.now() - timedelta(days=7)
        ).count()
        
        recent_incidents = SecurityIncident.objects.filter(
            incident_date__gte=timezone.now() - timedelta(days=7)
        ).count()
        
        recent_reservations = AmenityReservation.objects.filter(
            created_at__gte=timezone.now() - timedelta(days=7)
        ).count()
        
        recent_work_orders = WorkOrder.objects.filter(
            created_at__gte=timezone.now() - timedelta(days=7)
        ).count()
        
        return Response({
            'total_users': total_users,
            'total_units': total_units,
            'occupied_units': occupied_units,
            'occupancy_rate': round((occupied_units / total_units * 100) if total_units > 0 else 0, 2),
            'pending_charges': pending_charges,
            'total_pending_amount': total_pending_amount,
            'recent_activity': {
                'notices': recent_notices,
                'access_events': recent_access_events,
                'incidents': recent_incidents,
                'reservations': recent_reservations,
                'work_orders': recent_work_orders
            }
        })