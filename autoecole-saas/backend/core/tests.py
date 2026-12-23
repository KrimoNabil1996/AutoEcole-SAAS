from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from .models import Organization, Branch, UserProfile, Student

class TenantIsolationTests(TestCase):
    def setUp(self):
        User=get_user_model()
        self.a=Organization.objects.create(name="Auto-école A",slug="a")
        self.b=Organization.objects.create(name="Auto-école B",slug="b")
        self.ba=Branch.objects.create(organization=self.a,name="Agence A")
        self.bb=Branch.objects.create(organization=self.b,name="Agence B")
        self.user=User.objects.create_user(username="secretariat",password="StrongPass!234")
        UserProfile.objects.create(user=self.user,organization=self.a,branch=self.ba,role="SECRETARY")
        Student.objects.create(organization=self.a,branch=self.ba,first_name="A",last_name="One")
        Student.objects.create(organization=self.b,branch=self.bb,first_name="B",last_name="Two")
        self.client=APIClient()
        self.client.force_authenticate(self.user)

    def test_list_is_tenant_scoped(self):
        response=self.client.get("/api/students/")
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.data["count"],1)

    def test_other_tenant_object_is_hidden(self):
        other=Student.objects.get(organization=self.b)
        self.assertEqual(self.client.get(f"/api/students/{other.pk}/").status_code,404)
