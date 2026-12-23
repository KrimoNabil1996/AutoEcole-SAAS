from rest_framework import serializers
from .models import *

class TenantSerializer(serializers.ModelSerializer):
    class Meta:
        fields='__all__'
        read_only_fields=('created_at','updated_at','organization')
    def validate(self, attrs):
        request=self.context.get('request')
        profile=getattr(getattr(request,'user',None),'profile',None)
        org=profile.organization if profile else None
        for name in ('branch','student','package','instructor','vehicle','session','payment'):
            obj=attrs.get(name)
            if obj and org and getattr(obj,'organization_id',org.pk)!=org.pk:
                raise serializers.ValidationError({name:'Cette ressource appartient à une autre organisation.'})
        return attrs

class OrganizationSerializer(serializers.ModelSerializer):
    class Meta: model=Organization; fields='__all__'; read_only_fields=('created_at','updated_at')
class BranchSerializer(TenantSerializer):
    class Meta(TenantSerializer.Meta): model=Branch
class StudentSerializer(TenantSerializer):
    driving_remaining=serializers.IntegerField(read_only=True)
    class Meta(TenantSerializer.Meta): model=Student
class PackageSerializer(TenantSerializer):
    class Meta(TenantSerializer.Meta): model=Package
class InstructorSerializer(TenantSerializer):
    class Meta(TenantSerializer.Meta): model=Instructor
class VehicleSerializer(TenantSerializer):
    class Meta(TenantSerializer.Meta): model=Vehicle
class LessonSerializer(TenantSerializer):
    class Meta(TenantSerializer.Meta): model=Lesson; read_only_fields=('created_at','updated_at','organization','idempotency_key','completed_at')
class ExamSessionSerializer(TenantSerializer):
    class Meta(TenantSerializer.Meta): model=ExamSession
class PaymentSerializer(TenantSerializer):
    class Meta(TenantSerializer.Meta): model=Payment; read_only_fields=('created_at','updated_at','organization','receipt_number')
class StudentDocumentSerializer(TenantSerializer):
    class Meta(TenantSerializer.Meta): model=StudentDocument
class CreditEntrySerializer(TenantSerializer):
    class Meta(TenantSerializer.Meta): model=CreditEntry; read_only_fields=('created_at','updated_at','organization','actor')
class CashSessionSerializer(TenantSerializer):
    class Meta(TenantSerializer.Meta): model=CashSession; read_only_fields=('created_at','updated_at','organization','opened_by','closed_by','closed_at')
class RefundSerializer(TenantSerializer):
    class Meta(TenantSerializer.Meta): model=Refund; read_only_fields=('created_at','updated_at','organization','actor')
class VehicleMaintenanceSerializer(TenantSerializer):
    class Meta(TenantSerializer.Meta): model=VehicleMaintenance
class NotificationSerializer(TenantSerializer):
    class Meta(TenantSerializer.Meta): model=Notification; read_only_fields=('created_at','updated_at','organization','sent_at')
class SubscriptionInvoiceSerializer(TenantSerializer):
    class Meta(TenantSerializer.Meta): model=SubscriptionInvoice; read_only_fields=('created_at','updated_at','organization')

class ExamRegistrationSerializer(serializers.ModelSerializer):
    class Meta: model=ExamRegistration; fields='__all__'; read_only_fields=('created_at','updated_at')
    def validate(self,attrs):
        request=self.context.get('request'); p=getattr(getattr(request,'user',None),'profile',None)
        session=attrs.get('session',getattr(self.instance,'session',None)); student=attrs.get('student',getattr(self.instance,'student',None))
        if p and (session.organization_id!=p.organization_id or student.organization_id!=p.organization_id):
            raise serializers.ValidationError('Dossier ou session hors organisation.')
        return attrs
