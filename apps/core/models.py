import uuid
from django.db import models


class TenantQuerySet(models.QuerySet):
    """
    QuerySet personalizado para garantizar el aislamiento multi-tenant estricto.
    """
    def for_tenant(self, empresa):
        if empresa is None:
            return self.none()
        return self.filter(empresa=empresa)


class TenantManager(models.Manager):
    """
    Manager que expone métodos para consultar únicamente datos de una empresa dada.
    """
    def get_queryset(self):
        return TenantQuerySet(self.model, using=self._db)

    def for_tenant(self, empresa):
        return self.get_queryset().for_tenant(empresa)


class BaseUUIDModel(models.Model):
    """
    Clase abstracta base con clave primaria UUIDv4 y estampas de auditoría.
    Evita la enumeración secuencial de recursos en URLs públicas.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class TenantModel(BaseUUIDModel):
    """
    Clase abstracta de la que heredan todos los modelos de negocio multi-tenant.
    Impone una clave foránea obligatoria a 'empresas.Empresa'.
    """
    empresa = models.ForeignKey(
        'empresas.Empresa',
        on_delete=models.CASCADE,
        related_name='%(app_label)s_%(class)s_set',
        db_index=True,
    )

    objects = TenantManager()
    all_objects = models.Manager()

    class Meta(BaseUUIDModel.Meta):
        abstract = True
