from django.test import TestCase
from apps.access.engine import check_access
from apps.accounts.models import Role


class CheckAccessTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        from django.core.management import call_command
        call_command("seed")

    def test_admin_read_all(self):
        role = Role.objects.get(code="admin")
        self.assertTrue(check_access(role.id, "orders", "read", is_owner=False))

    def test_user_own_order(self):
        role = Role.objects.get(code="user")
        self.assertTrue(check_access(role.id, "orders", "read", is_owner=True))

    def test_user_foreign_order(self):
        role = Role.objects.get(code="user")
        self.assertFalse(check_access(role.id, "orders", "read", is_owner=False))

    def test_user_orders_list_allowed(self):
        role = Role.objects.get(code="user")
        self.assertTrue(check_access(role.id, "orders", "read", is_owner=None))

    def test_guest_cannot_read_orders(self):
        role = Role.objects.get(code="guest")
        self.assertFalse(check_access(role.id, "orders", "read"))