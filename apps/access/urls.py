from django.urls import path

from apps.access.views import (
    AccessRuleDetail,
    AccessRuleList,
    BusinessElementList,
    RoleList,
)

urlpatterns = [
    path("roles/", RoleList.as_view()),
    path("business-elements/", BusinessElementList.as_view()),
    path("access-rules/", AccessRuleList.as_view()),
    path("access-rules/<int:pk>", AccessRuleDetail.as_view()),
]
