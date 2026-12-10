import uuid
from typing import Any
from django.db import models
from django.contrib.auth.models import AbstractUser


class Usuario(AbstractUser):
    """
    Modelo de Usuario personalizado con soporte multi-tenant y roles de acceso.
    """
    ROL_SUPERADMIN = 'SUPERADMIN'
    ROL_ADMIN_EMPRESA = 'ADMIN_EMPRESA'
    ROL_SUPERVISOR = 'SUPERVISOR'
    ROL_EMPLEADO = 'EMPLEADO'

    ROLES_CHOICES = [
        (ROL_SUPERADMIN, 'Superadministrador SaaS (Plataforma)'),
        (ROL_ADMIN_EMPRESA, 'Administrador de Empresa (Patrón / RRHH)'),
        (ROL_SUPERVISOR, 'Supervisor de Turno'),
        (ROL_EMPLEADO, 'Empleado'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    rol = models.CharField(max_length=20, choices=ROLES_CHOICES, default=ROL_ADMIN_EMPRESA, db_index=True)
    empresa = models.ForeignKey(
        'empresas.Empresa',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='usuarios',
        db_index=True,
        help_text="Empresa a la que pertenece el usuario. Null para Superadmins globales."
    )

    class Meta(AbstractUser.Meta):
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'

    @property
    def is_superadmin(self) -> bool:
        return bool(self.is_superuser) or str(self.rol) == self.ROL_SUPERADMIN

    @property
    def is_admin_empresa(self) -> bool:
        return str(self.rol) == self.ROL_ADMIN_EMPRESA

    def can_access_tenant(self, target_empresa: Any) -> bool:
        """
        Regla de autorización estricta: Superadmin accede a todo;
        los demás solo a su propia empresa asignada.
        """
        if self.is_superadmin:
            return True
        empresa_val = getattr(self, 'empresa', None)
        if not empresa_val or not target_empresa:
            return False
        tenant_id = getattr(self, 'empresa_id', getattr(empresa_val, 'id', None))
        target_id = getattr(target_empresa, 'id', target_empresa)
        return str(tenant_id) == str(target_id)

    def __str__(self) -> str:
        tenant_str = str(getattr(self, 'empresa', None) or 'Global')
        return f"{self.username} ({self.rol}) - [{tenant_str}]"
