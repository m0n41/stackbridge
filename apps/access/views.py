from rest_framework.exceptions import NotFound
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.access.decorators import require_permission
from apps.access.models import AccessRoleRule, BusinessElement
from apps.access.serializers import (
    AccessRuleSerializer,
    BusinessElementSerializer,
    RoleSerializer,
)
from apps.accounts.models import Role


class RoleList(APIView):
    @require_permission(element="access_rules", action="read")
    def get(self, request):
        roles = Role.objects.all()
        return Response(RoleSerializer(roles, many=True).data)


class BusinessElementList(APIView):
    @require_permission(element="access_rules", action="read")
    def get(self, request):
        elements = BusinessElement.objects.all()
        return Response(BusinessElementSerializer(elements, many=True).data)


class AccessRuleList(APIView):
    @require_permission(element="access_rules", action="read")
    def get(self, request):
        rules = AccessRoleRule.objects.select_related("role", "element").all()
        return Response(AccessRuleSerializer(rules, many=True).data)

    @require_permission(element="access_rules", action="create")
    def post(self, request):
        serializer = AccessRuleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=201)


class AccessRuleDetail(APIView):
    def _get(self, pk):
        rule = AccessRoleRule.objects.filter(pk=pk).first()
        if rule is None:
            raise NotFound()
        return rule

    @require_permission(element="access_rules", action="read")
    def get(self, request, pk):
        return Response(AccessRuleSerializer(self._get(pk)).data)

    @require_permission(element="access_rules", action="update")
    def patch(self, request, pk):
        rule = self._get(pk)
        serializer = AccessRuleSerializer(rule, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @require_permission(element="access_rules", action="delete")
    def delete(self, request, pk):
        self._get(pk).delete()
        return Response(status=204)
