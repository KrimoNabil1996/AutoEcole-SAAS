from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
import uuid

class TimeStamped(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta: abstract = True

class Organization(TimeStamped):
    name = models.CharField(max_length=180)
    slug = models.SlugField(unique=True)
    plan = models.CharField(max_length=20, choices=[("ESSENTIAL","Essentiel"),("PRO","Pro"),("ENTERPRISE","Entreprise")], default="ESSENTIAL")
    subscription_status = models.CharField(max_length=20, choices=[("TRIAL","Essai"),("ACTIVE","Actif"),("EXPIRED","Expiré"),("SUSPENDED","Suspendu")], default="TRIAL")
    subscription_ends_at = models.DateTimeField(null=True, blank=True)
    def __str__(self): return self.name

class Branch(TimeStamped):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="branches")
    name = models.CharField(max_length=120)
    address = models.TextField(blank=True)
    phone = models.CharField(max_length=40, blank=True)
    timezone = models.CharField(max_length=64, default="Africa/Algiers")
    currency = models.CharField(max_length=3, default="DZD")
    class Meta: unique_together = [("organization","name")]
    def __str__(self): return f"{self.name} — {self.organization}"

class UserProfile(TimeStamped):
    ROLE_CHOICES = [("DIRECTOR","Directeur"),("SECRETARY","Secrétariat"),("INSTRUCTOR","Moniteur"),("CASHIER","Caissier"),("FLEET","Responsable parc"),("STUDENT","Candidat")]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE)
    branch = models.ForeignKey(Branch, null=True, blank=True, on_delete=models.SET_NULL)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="SECRETARY")
    def __str__(self): return f"{self.user} ({self.role})"

class Package(TimeStamped):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="packages")
    name = models.CharField(max_length=120)
    category = models.CharField(max_length=30, default="B")
    price_dzd = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    code_lessons = models.PositiveIntegerField(default=0)
    driving_lessons = models.PositiveIntegerField(default=0)
    extra_lesson_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    active = models.BooleanField(default=True)
    def __str__(self): return f"{self.name} ({self.price_dzd} DZD)"

class Student(TimeStamped):
    STATUS = [(x,x.replace("_"," ").title()) for x in ["PROSPECT","REGISTERED","ACTIVE","READY","SUMMONED","EXAMINED","SUSPENDED","ARCHIVED"]]
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="students")
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT)
    package = models.ForeignKey(Package, null=True, blank=True, on_delete=models.SET_NULL)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=40, blank=True)
    email = models.EmailField(blank=True)
    birth_date = models.DateField(null=True, blank=True)
    category = models.CharField(max_length=30, default="B")
    status = models.CharField(max_length=20, choices=STATUS, default="PROSPECT")
    notes = models.TextField(blank=True)
    code_purchased = models.PositiveIntegerField(default=0)
    code_reserved = models.PositiveIntegerField(default=0)
    code_completed = models.PositiveIntegerField(default=0)
    driving_purchased = models.PositiveIntegerField(default=0)
    driving_reserved = models.PositiveIntegerField(default=0)
    driving_completed = models.PositiveIntegerField(default=0)
    def __str__(self): return f"{self.first_name} {self.last_name}"
    @property
    def driving_remaining(self): return self.driving_purchased-self.driving_reserved-self.driving_completed

class Instructor(TimeStamped):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="instructors")
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=40, blank=True)
    categories = models.JSONField(default=list, blank=True)
    active = models.BooleanField(default=True)
    def __str__(self): return f"{self.first_name} {self.last_name}"

class Vehicle(TimeStamped):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="vehicles")
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT)
    registration = models.CharField(max_length=30)
    brand = models.CharField(max_length=80, blank=True)
    model = models.CharField(max_length=80, blank=True)
    category = models.CharField(max_length=30, default="B")
    odometer_km = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)
    immobilized = models.BooleanField(default=False)
    immobilization_reason = models.TextField(blank=True)
    class Meta: unique_together = [("organization","registration")]
    def __str__(self): return f"{self.registration} — {self.brand} {self.model}"

class Lesson(TimeStamped):
    TYPES = [("CODE","Code"),("DRIVING","Conduite")]
    STATUSES = [("PLANNED","Planifiée"),("CONFIRMED","Confirmée"),("COMPLETED","Réalisée"),("CANCELLED","Annulée"),("CONFLICT","À traiter")]
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="lessons")
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT)
    student = models.ForeignKey(Student, on_delete=models.PROTECT, related_name="lessons")
    instructor = models.ForeignKey(Instructor, null=True, blank=True, on_delete=models.PROTECT)
    vehicle = models.ForeignKey(Vehicle, null=True, blank=True, on_delete=models.PROTECT)
    lesson_type = models.CharField(max_length=10, choices=TYPES, default="DRIVING")
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    actual_minutes = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=12, choices=STATUSES, default="PLANNED")
    attendance = models.CharField(max_length=12, choices=[("PRESENT","Présent"),("ABSENT","Absent"),("UNKNOWN","À confirmer")], default="UNKNOWN")
    notes = models.TextField(blank=True)
    idempotency_key = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    class Meta: ordering = ["starts_at"]
    def __str__(self): return f"{self.student} — {self.starts_at:%d/%m/%Y %H:%M}"

class ExamSession(TimeStamped):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="exam_sessions")
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT)
    title = models.CharField(max_length=160)
    category = models.CharField(max_length=30, default="B")
    scheduled_at = models.DateTimeField()
    location = models.CharField(max_length=200, blank=True)
    quota = models.PositiveIntegerField(default=0)
    students = models.ManyToManyField(Student, through="ExamRegistration", blank=True)
    def __str__(self): return self.title

class ExamRegistration(TimeStamped):
    session = models.ForeignKey(ExamSession, on_delete=models.CASCADE)
    student = models.ForeignKey(Student, on_delete=models.PROTECT)
    attempt = models.PositiveIntegerField(default=1)
    eligibility_checked = models.BooleanField(default=False)
    result = models.CharField(max_length=20, choices=[("PENDING","En attente"),("PASSED","Reçu"),("FAILED","Ajourné"),("ABSENT","Absent"),("POSTPONED","Reporté")], default="PENDING")
    result_source = models.CharField(max_length=30, default="INTERNAL")
    class Meta: unique_together = [("session","student","attempt")]

class Payment(TimeStamped):
    METHODS = [("CASH","Espèces"),("TRANSFER","Virement"),("OTHER","Autre")]
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="payments")
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT)
    student = models.ForeignKey(Student, on_delete=models.PROTECT, related_name="payments")
    amount_dzd = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0.01)])
    method = models.CharField(max_length=10, choices=METHODS, default="CASH")
    reference = models.CharField(max_length=80, blank=True)
    receipt_number = models.CharField(max_length=40, unique=True, editable=False)
    paid_at = models.DateTimeField(default=timezone.now)
    note = models.TextField(blank=True)
    def save(self,*args,**kwargs):
        if not self.receipt_number: self.receipt_number = f"REC-{timezone.now():%Y%m%d}-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args,**kwargs)
    def __str__(self): return f"{self.receipt_number} — {self.amount_dzd} DZD"

class AuditLog(TimeStamped):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    action = models.CharField(max_length=100)
    object_type = models.CharField(max_length=100)
    object_id = models.CharField(max_length=64)
    details = models.JSONField(default=dict, blank=True)
    class Meta: ordering = ["-created_at"]

class StudentDocument(TimeStamped):
    STATES=[('RECEIVED','Reçue'),('APPROVED','Validée'),('CORRECTION','À corriger'),('EXPIRED','Expirée')]
    organization=models.ForeignKey(Organization,on_delete=models.CASCADE)
    student=models.ForeignKey(Student,on_delete=models.CASCADE,related_name='documents')
    kind=models.CharField(max_length=80)
    file=models.FileField(upload_to='private/student-documents/',null=True,blank=True)
    state=models.CharField(max_length=12,choices=STATES,default='RECEIVED')
    checked_by=models.ForeignKey(settings.AUTH_USER_MODEL,null=True,blank=True,on_delete=models.SET_NULL)
    checked_at=models.DateTimeField(null=True,blank=True)
    expires_at=models.DateField(null=True,blank=True)
    note=models.TextField(blank=True)

class CreditEntry(TimeStamped):
    TYPES=[('PURCHASE','Achat'),('RESERVE','Réservation'),('RELEASE','Libération'),('CONSUME','Consommation'),('ADJUST','Ajustement'),('REFUND','Avoir')]
    organization=models.ForeignKey(Organization,on_delete=models.CASCADE)
    student=models.ForeignKey(Student,on_delete=models.PROTECT,related_name='credit_entries')
    lesson_type=models.CharField(max_length=10,choices=Lesson.TYPES)
    quantity=models.IntegerField()
    operation_key=models.UUIDField(default=uuid.uuid4,unique=True)
    kind=models.CharField(max_length=10,choices=TYPES)
    reason=models.CharField(max_length=240,blank=True)
    actor=models.ForeignKey(settings.AUTH_USER_MODEL,null=True,on_delete=models.SET_NULL)

class CashSession(TimeStamped):
    organization=models.ForeignKey(Organization,on_delete=models.CASCADE)
    branch=models.ForeignKey(Branch,on_delete=models.PROTECT)
    opened_by=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name='cash_openings')
    closed_by=models.ForeignKey(settings.AUTH_USER_MODEL,null=True,blank=True,on_delete=models.PROTECT,related_name='cash_closings')
    opening_amount=models.DecimalField(max_digits=12,decimal_places=2,default=0)
    closing_amount=models.DecimalField(max_digits=12,decimal_places=2,null=True,blank=True)
    opened_at=models.DateTimeField(default=timezone.now)
    closed_at=models.DateTimeField(null=True,blank=True)
    note=models.TextField(blank=True)

class Refund(TimeStamped):
    organization=models.ForeignKey(Organization,on_delete=models.CASCADE)
    payment=models.ForeignKey(Payment,on_delete=models.PROTECT,related_name='refunds')
    amount_dzd=models.DecimalField(max_digits=12,decimal_places=2,validators=[MinValueValidator(0.01)])
    reason=models.TextField()
    reference=models.CharField(max_length=80,blank=True)
    actor=models.ForeignKey(settings.AUTH_USER_MODEL,null=True,on_delete=models.SET_NULL)

class VehicleMaintenance(TimeStamped):
    organization=models.ForeignKey(Organization,on_delete=models.CASCADE)
    vehicle=models.ForeignKey(Vehicle,on_delete=models.CASCADE,related_name='maintenance')
    title=models.CharField(max_length=160)
    due_date=models.DateField(null=True,blank=True)
    odometer_km=models.PositiveIntegerField(null=True,blank=True)
    cost_dzd=models.DecimalField(max_digits=12,decimal_places=2,default=0)
    completed=models.BooleanField(default=False)
    notes=models.TextField(blank=True)

class Notification(TimeStamped):
    organization=models.ForeignKey(Organization,on_delete=models.CASCADE)
    user=models.ForeignKey(settings.AUTH_USER_MODEL,null=True,blank=True,on_delete=models.CASCADE)
    student=models.ForeignKey(Student,null=True,blank=True,on_delete=models.CASCADE)
    channel=models.CharField(max_length=12,choices=[('IN_APP','Application'),('EMAIL','Email'),('SMS','SMS')],default='IN_APP')
    title=models.CharField(max_length=180)
    message=models.TextField()
    sent_at=models.DateTimeField(null=True,blank=True)
    read_at=models.DateTimeField(null=True,blank=True)
    status=models.CharField(max_length=12,choices=[('PENDING','En attente'),('SENT','Envoyée'),('FAILED','Échec')],default='PENDING')

class SubscriptionInvoice(TimeStamped):
    organization=models.ForeignKey(Organization,on_delete=models.CASCADE)
    plan=models.CharField(max_length=20,choices=Organization._meta.get_field('plan').choices)
    amount_dzd=models.DecimalField(max_digits=12,decimal_places=2)
    period_start=models.DateField()
    period_end=models.DateField()
    reference=models.CharField(max_length=80,unique=True)
    status=models.CharField(max_length=12,choices=[('DUE','À payer'),('PAID','Payée'),('VOID','Annulée')],default='DUE')
    paid_at=models.DateTimeField(null=True,blank=True)
