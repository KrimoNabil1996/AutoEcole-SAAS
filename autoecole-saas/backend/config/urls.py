from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from core.views import *
from config.auth_views import session_info, login_view, logout_view
router = DefaultRouter()
for prefix, view, basename in [
 ("organizations", OrganizationViewSet, "organization"), ("branches", BranchViewSet, "branch"),
 ("students", StudentViewSet, "student"), ("packages", PackageViewSet, "package"),
 ("instructors", InstructorViewSet, "instructor"), ("vehicles", VehicleViewSet, "vehicle"),
 ("lessons", LessonViewSet, "lesson"), ("exam-sessions", ExamSessionViewSet, "exam-session"), ("exam-registrations", ExamRegistrationViewSet, "exam-registration"),
 ("payments", PaymentViewSet, "payment"), ("student-documents", StudentDocumentViewSet, "student-document"),
 ("credit-entries", CreditEntryViewSet, "credit-entry"), ("cash-sessions", CashSessionViewSet, "cash-session"),
 ("refunds", RefundViewSet, "refund"), ("vehicle-maintenance", VehicleMaintenanceViewSet, "vehicle-maintenance"),
 ("notifications", NotificationViewSet, "notification"), ("subscription-invoices", SubscriptionInvoiceViewSet, "subscription-invoice"),
]:
 router.register(prefix, view, basename=basename)
urlpatterns = [path("admin/", admin.site.urls), path("api/dashboard/", dashboard), path("api/session/", session_info), path("api/login/", login_view), path("api/logout/", logout_view), path("api/", include(router.urls)), path("api-auth/", include("rest_framework.urls"))]
