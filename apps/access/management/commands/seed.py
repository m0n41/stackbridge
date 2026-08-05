from django.core.management.base import BaseCommand
from django.db import transaction

from apps.access.models import AccessRoleRule, BusinessElement
from apps.accounts.models import Role, User
from apps.accounts.services.passwords import hash_password

PASSWORD = "Passw0rd!"


class Command(BaseCommand):
    help = "Заполняет базу тестовыми данными"

    @transaction.atomic
    def handle(self, *args, **options):
        roles = [
            ("admin", "Администратор"),
            ("manager", "Менеджер"),
            ("user", "Пользователь"),
            ("guest", "Гость"),
        ]
        for code, name in roles:
            Role.objects.get_or_create(code=code, defaults={"name": name})

        elements = [
            ("users", "Пользователи"),
            ("products", "Товары"),
            ("shops", "Магазины"),
            ("orders", "Заказы"),
            ("access_rules", "Правила доступа"),
        ]
        for code, name in elements:
            BusinessElement.objects.get_or_create(code=code, defaults={"name": name})

        # role, element, read, read_all, create, update, update_all, delete, delete_all
        rules = [
            ("admin",   "users",        True,  True,  True,  True,  True,  True,  True),
            ("admin",   "products",     True,  True,  True,  True,  True,  True,  True),
            ("admin",   "shops",        True,  True,  True,  True,  True,  True,  True),
            ("admin",   "orders",       True,  True,  True,  True,  True,  True,  True),
            ("admin",   "access_rules", True,  True,  True,  True,  True,  True,  True),

            ("manager", "users",        True,  True,  False, True,  False, False, False),
            ("manager", "products",     True,  True,  True,  True,  True,  True,  False),
            ("manager", "shops",        True,  True,  False, False, False, False, False),
            ("manager", "orders",       True,  True,  True,  True,  True,  False, False),
            ("manager", "access_rules", True,  True,  False, False, False, False, False),

            ("user",    "users",        True,  False, False, True,  False, True,  False),
            ("user",    "products",     True,  True,  False, False, False, False, False),
            ("user",    "shops",        True,  True,  False, False, False, False, False),
            ("user",    "orders",       True,  False, True,  True,  False, True,  False),
            ("user",    "access_rules", False, False, False, False, False, False, False),

            ("guest",   "users",        False, False, False, False, False, False, False),
            ("guest",   "products",     True,  True,  False, False, False, False, False),
            ("guest",   "shops",        True,  True,  False, False, False, False, False),
            ("guest",   "orders",       False, False, False, False, False, False, False),
            ("guest",   "access_rules", False, False, False, False, False, False, False),
        ]

        for (role_code, element_code, read, read_all, create,
             update, update_all, delete, delete_all) in rules:
            role = Role.objects.get(code=role_code)
            element = BusinessElement.objects.get(code=element_code)

            AccessRoleRule.objects.update_or_create(
                role=role,
                element=element,
                defaults={
                    "read_permission": read,
                    "read_all_permission": read_all,
                    "create_permission": create,
                    "update_permission": update,
                    "update_all_permission": update_all,
                    "delete_permission": delete,
                    "delete_all_permission": delete_all,
                },
            )

        users = [
            ("admin@test.com", "Иванов", "Иван", "Иванович", "admin"),
            ("manager@test.com", "Петров", "Пётр", "Петрович", "manager"),
            ("user1@test.com", "Сидоров", "Сидор", "Сидорович", "user"),
            ("user2@test.com", "Кузнецова", "Мария", "Сергеевна", "user"),
        ]
        for email, last_name, first_name, middle_name, role_code in users:
            role = Role.objects.get(code=role_code)
            User.objects.update_or_create(
                email=email,
                defaults={
                    "password_hash": hash_password(PASSWORD),
                    "first_name": first_name,
                    "last_name": last_name,
                    "middle_name": middle_name,
                    "role": role,
                    "is_active": True,
                    "deleted_at": None,
                },
            )

        self.stdout.write("Готово.")
        self.stdout.write(f"Ролей: {Role.objects.count()}")
        self.stdout.write(f"Объектов: {BusinessElement.objects.count()}")
        self.stdout.write(f"Правил: {AccessRoleRule.objects.count()}")
        self.stdout.write(f"Пользователей (пароль у всех {PASSWORD}):")
        for user in User.objects.all():
            self.stdout.write(f"  id={user.id}  {user.email}  {user.role.code}")
