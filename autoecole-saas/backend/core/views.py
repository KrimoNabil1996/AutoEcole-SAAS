import uuid
from decimal import Decimal
from django.db import transaction
from django.db.models import Sum, Count, Q
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied, ValidationError
from .models import *
from .serializers import *

class TenantViewSet(viewsets.ModelViewSet):
    def get_queryset(self):
        qs=super().get_queryset(); u=self.request.user
        if u.is_superuser:return qs
        p=getattr(u,'profile',None)
        if not p:return qs.none()
        qs=qs.filter(organization_id=p.organization_id)
        if p.branch_id and self.request.query_params.get('all_branches')!='1':
            if any(f.name=='branch' for f in qs.model._meta.fields): qs=qs.filter(branch_id=p.branch_id)
        return qs
    def perform_create(self,serializer):
        u=self.request.user; p=getattr(u,'profile',None)
        if u.is_superuser:
            serializer.save(); return
        if not p: raise PermissionDenied('Profil organisation requis.')
        serializer.save(organization=p.organization)
    def perform_update(self,serializer):
        if not self.request.user.is_superuser and not getattr(self.request.user,'profile',None): raise PermissionDenied()
        serializer.save(organization=getattr(self.request.user,'profile',None).organization) if not self.request.user.is_superuser else serializer.save()

class OrganizationViewSet(viewsets.ModelViewSet):
    queryset=Organization.objects.all(); serializer_class=OrganizationSerializer
    def get_queryset(self):
        if self.request.user.is_superuser:return self.queryset
        p=getattr(self.request.user,'profile',None); return self.queryset.filter(pk=p.organization_id) if p else self.queryset.none()
    def perform_create(self,s):
        if not self.request.user.is_superuser: raise PermissionDenied()
        s.save()
    def perform_update(self,s):
        if not self.request.user.is_superuser: raise PermissionDenied()
        s.save()
    def perform_destroy(self,obj):
        if not self.request.user.is_superuser: raise PermissionDenied()
        obj.delete()

class BranchViewSet(TenantViewSet): queryset=Branch.objects.all(); serializer_class=BranchSerializer
class StudentViewSet(TenantViewSet):
    queryset=Student.objects.select_related('branch','package').all(); serializer_class=StudentSerializer
    search_fields=['first_name','last_name','phone','email']; filterset_fields=['status','category','branch']
    def perform_create(self,s):
        p=getattr(self.request.user,'profile',None)
        if not p: raise PermissionDenied()
        package=s.validated_data.get('package')
        extra={}
        if package:
            if package.organization_id!=p.organization_id: raise ValidationError('Forfait hors organisation.')
            extra.update(code_purchased=package.code_lessons,driving_purchased=package.driving_lessons)
        s.save(organization=p.organization,**extra)
class PackageViewSet(TenantViewSet): queryset=Package.objects.all(); serializer_class=PackageSerializer
class InstructorViewSet(TenantViewSet): queryset=Instructor.objects.all(); serializer_class=InstructorSerializer
class VehicleViewSet(TenantViewSet):
    queryset=Vehicle.objects.all(); serializer_class=VehicleSerializer; filterset_fields=['category','active','immobilized','branch']
class LessonViewSet(TenantViewSet):
    queryset=Lesson.objects.select_related('student','instructor','vehicle','branch').all(); serializer_class=LessonSerializer
    filterset_fields=['status','lesson_type','branch','instructor','vehicle','student']; ordering_fields=['starts_at','created_at']
    def perform_create(self,s):
        p=getattr(self.request.user,'profile',None)
        if not p: raise PermissionDenied('Un profil d’organisation est requis pour réserver.')
        d=s.validated_data; start=d['starts_at']; end=d['ends_at']; org=p.organization
        if end<=start: raise ValidationError('La fin doit être postérieure au début.')
        if d['student'].organization_id!=org.id: raise ValidationError('Candidat hors organisation.')
        if d.get('instructor') and d['instructor'].organization_id!=org.id: raise ValidationError('Moniteur hors organisation.')
        if d.get('vehicle') and (d['vehicle'].organization_id!=org.id or d['vehicle'].immobilized): raise ValidationError('Véhicule indisponible ou hors organisation.')
        with transaction.atomic():
            for field in ('student','instructor','vehicle'):
                obj=d.get(field)
                if obj and Lesson.objects.select_for_update().filter(organization=org,status__in=['PLANNED','CONFIRMED'],starts_at__lt=end,ends_at__gt=start,**{field:obj}).exists(): raise ValidationError(f'Conflit de disponibilité : {field}.')
            student=d['student']
            if d.get('lesson_type','DRIVING')=='DRIVING':
                student=Student.objects.select_for_update().get(pk=student.pk)
                if student.driving_purchased-student.driving_reserved-student.driving_completed<=0: raise ValidationError('Aucun crédit de conduite disponible.')
                student.driving_reserved+=1; student.save(update_fields=['driving_reserved'])
            s.save(organization=org)
    @action(detail=True,methods=['post'])
    @transaction.atomic
    def complete(self,request,pk=None):
        lesson=self.get_object(); key=request.data.get('operation_key')
        if lesson.status=='COMPLETED': return Response(self.get_serializer(lesson).data)
        if lesson.status not in ('PLANNED','CONFIRMED'): raise ValidationError('Séance non réalisable.')
        student=Student.objects.select_for_update().get(pk=lesson.student_id)
        if lesson.lesson_type=='DRIVING':
            available=student.driving_purchased-student.driving_completed
            if available<=0: raise ValidationError('Crédit conduite insuffisant.')
            student.driving_completed+=1; student.driving_reserved=max(0,student.driving_reserved-1); student.save(update_fields=['driving_completed','driving_reserved'])
        lesson.actual_minutes=int(request.data.get('actual_minutes') or (lesson.ends_at-lesson.starts_at).total_seconds()/60)
        lesson.attendance=request.data.get('attendance','PRESENT'); lesson.notes=request.data.get('notes',lesson.notes); lesson.status='COMPLETED'; lesson.completed_at=timezone.now(); lesson.save()
        CreditEntry.objects.create(organization=lesson.organization,student=student,lesson_type=lesson.lesson_type,quantity=-1,kind='CONSUME',reason=f'Séance {lesson.pk}',operation_key=key or uuid.uuid4(),actor=request.user)
        AuditLog.objects.create(organization=lesson.organization,actor=request.user,action='LESSON_COMPLETED',object_type='Lesson',object_id=str(lesson.pk))
        return Response(self.get_serializer(lesson).data)
class ExamSessionViewSet(TenantViewSet): queryset=ExamSession.objects.all(); serializer_class=ExamSessionSerializer
class ExamRegistrationViewSet(viewsets.ModelViewSet):
    serializer_class=ExamRegistrationSerializer
    def get_queryset(self):
        p=getattr(self.request.user,'profile',None)
        return ExamRegistration.objects.filter(session__organization=p.organization).select_related('student','session') if p else ExamRegistration.objects.none()
    @transaction.atomic
    def perform_create(self,s):
        p=getattr(self.request.user,'profile',None)
        if not p: raise PermissionDenied()
        session=s.validated_data['session']; student=s.validated_data['student']
        if session.organization_id!=p.organization_id or student.organization_id!=p.organization_id: raise ValidationError('Dossier hors organisation.')
        if session.quota and session.students.count()>=session.quota: raise ValidationError('Quota de session atteint.')
        if session.category!=student.category: raise ValidationError('Catégorie incompatible.')
        s.save()
class PaymentViewSet(TenantViewSet): queryset=Payment.objects.select_related('student').all(); serializer_class=PaymentSerializer; filterset_fields=['method','branch','student']
    
class StudentDocumentViewSet(TenantViewSet): queryset=StudentDocument.objects.all(); serializer_class=StudentDocumentSerializer; filterset_fields=['student','state']
    
class CreditEntryViewSet(TenantViewSet): queryset=CreditEntry.objects.all(); serializer_class=CreditEntrySerializer; filterset_fields=['student','lesson_type','kind']
class CashSessionViewSet(TenantViewSet):
    queryset=CashSession.objects.all(); serializer_class=CashSessionSerializer
    def perform_create(self,s):
        p=getattr(self.request.user,'profile',None)
        if not p: raise PermissionDenied()
        s.save(organization=p.organization,opened_by=self.request.user)
    @action(detail=True,methods=['post'])
    @transaction.atomic
    def close(self,request,pk=None):
        obj=self.get_object()
        if obj.closed_at: raise ValidationError('Caisse déjà clôturée.')
        obj.closing_amount=Decimal(str(request.data.get('closing_amount','0'))); obj.closed_at=timezone.now(); obj.closed_by=request.user; obj.save()
        return Response(self.get_serializer(obj).data)
class RefundViewSet(TenantViewSet):
    queryset=Refund.objects.select_related('payment').all(); serializer_class=RefundSerializer
    @transaction.atomic
    def perform_create(self,s):
        p=getattr(self.request.user,'profile',None)
        if not p: raise PermissionDenied()
        payment=Payment.objects.select_for_update().get(pk=s.validated_data['payment'].pk,organization=p.organization)
        already=payment.refunds.aggregate(v=Sum('amount_dzd'))['v'] or Decimal('0')
        if s.validated_data['amount_dzd']+already>payment.amount_dzd: raise ValidationError('Le remboursement dépasse le paiement initial.')
        s.save(organization=payment.organization,actor=self.request.user)
class VehicleMaintenanceViewSet(TenantViewSet): queryset=VehicleMaintenance.objects.all(); serializer_class=VehicleMaintenanceSerializer; filterset_fields=['vehicle','completed']
class NotificationViewSet(TenantViewSet): queryset=Notification.objects.all(); serializer_class=NotificationSerializer; filterset_fields=['status','channel']
class SubscriptionInvoiceViewSet(TenantViewSet): queryset=SubscriptionInvoice.objects.all(); serializer_class=SubscriptionInvoiceSerializer

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard(request):
    p=getattr(request.user,'profile',None)
    if not p:return Response({'detail':'Profil requis'},status=403)
    org=p.organization; now=timezone.localdate(); qs=Lesson.objects.filter(organization=org,starts_at__date=now)
    return Response({'students':Student.objects.filter(organization=org).count(),'active_students':Student.objects.filter(organization=org,status='ACTIVE').count(),'lessons_today':qs.count(),'lessons_completed':qs.filter(status='COMPLETED').count(),'vehicles_available':Vehicle.objects.filter(organization=org,active=True,immobilized=False).count(),'vehicles_total':Vehicle.objects.filter(organization=org).count(),'payments_month':str(Payment.objects.filter(organization=org,paid_at__year=now.year,paid_at__month=now.month).aggregate(v=Sum('amount_dzd'))['v'] or 0),'upcoming_lessons':LessonSerializer(Lesson.objects.filter(organization=org,starts_at__gte=timezone.now()).order_by('starts_at')[:8],many=True).data,'recent_students':StudentSerializer(Student.objects.filter(organization=org).order_by('-created_at')[:8],many=True).data})
