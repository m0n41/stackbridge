from rest_framework import serializers

from apps.access.models import AccessRoleRule, BusinessElement
from apps.accounts.models import Role


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ("id", "code", "name", "description")


class BusinessElementSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessElement
        fields = ("id", "code", "name", "description")


class AccessRuleSerializer(serializers.ModelSerializer):
    role = serializers.SlugRelatedField(
        queryset=Role.objects.all(), slug_field="code"
    )
    element = serializers.SlugRelatedField(
        queryset=BusinessElement.objects.all(), slug_field="code"
    )

    class Meta:
        model = AccessRoleRule
        fields = (
            "id",
            "role",
            "element",
            "read_permission",
            "read_all_permission",
            "create_permission",
            "update_permission",
            "update_all_permission",
            "delete_permission",
            "delete_all_permission",
        )
