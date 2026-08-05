from .models import AccessRoleRule


def check_access(role_id, element_code, action, is_owner=None) -> bool:
    rule = AccessRoleRule.objects.filter(role_id=role_id, element__code=element_code).first()
    if rule is None:
        return False

    if getattr(rule, f"{action}_all_permission", None) is True:
        return True

    if getattr(rule, f"{action}_permission") is True:
        if is_owner is None:
            return True
        if is_owner is True:
            return True
        if is_owner is False:
            return False

    return False
