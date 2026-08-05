from django.db import models

class BusinessElement(models.Model):
    """Элемент бизнес-логики, к которому можно привязать права доступа."""
    
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=255, blank=True)
    
    def __str__(self):
        return f"{self.name} ({self.code})"
    
    class Meta:
        db_table = "business_elements"
        verbose_name = "Элемент бизнес-логики"
        verbose_name_plural = "Элементы бизнес-логики"
    
class AccessRoleRule(models.Model):
    """Правила доступа для роли."""

    role = models.ForeignKey("accounts.Role", on_delete=models.CASCADE, related_name="rules")
    element = models.ForeignKey(BusinessElement, on_delete=models.CASCADE, related_name="rules")
    read_permission = models.BooleanField(default=False)
    read_all_permission = models.BooleanField(default=False)
    create_permission = models.BooleanField(default=False)
    update_permission = models.BooleanField(default=False)
    update_all_permission = models.BooleanField(default=False)
    delete_permission = models.BooleanField(default=False)
    delete_all_permission = models.BooleanField(default=False)
    
    class Meta:
        db_table = "access_roles_rules"
        ordering = ["id"]
        unique_together = ("role", "element")
        verbose_name = "Правило доступа"
        verbose_name_plural = "Правила доступа"
        