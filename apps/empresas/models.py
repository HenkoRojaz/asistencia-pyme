from django.db import models
from apps.core.models import BaseUUIDModel


class Empresa(BaseUUIDModel):
    """
    Entidad principal de Tenant (Empresa / Cliente del SaaS).
    Alberga la configuración de marca blanca, zona horaria y políticas de asistencia.
    """
    nombre = models.CharField(max_length=150, help_text="Razón social o nombre comercial")
    slug = models.SlugField(max_length=160, unique=True, db_index=True, help_text="Identificador único para subdominios o URLs")
    rfc = models.CharField(max_length=20, blank=True, default='', help_text="RFC fiscal en México")

    # White-label Branding (Tokens de diseño)
    logo = models.ImageField(upload_to='logos/', blank=True, null=True)
    color_primario = models.CharField(max_length=7, default='#2563EB', help_text="Color primario HEX (--brand-primary)")
    color_secundario = models.CharField(max_length=7, default='#1E40AF', help_text="Color secundario HEX (--brand-secondary)")

    # Políticas de Operación y Asistencia
    timezone = models.CharField(max_length=50, default='America/Mexico_City', help_text="Zona horaria IANA para reportes y pantallas")
    tolerancia_minutos = models.PositiveSmallIntegerField(default=10, help_text="Minutos de tolerancia antes de marcar retardo")
    requiere_foto = models.BooleanField(default=False, help_text="Si el kiosco toma foto pasiva en la checada")
    requiere_ubicacion = models.BooleanField(default=False, help_text="Si se exige geolocalización al checar")

    activa = models.BooleanField(default=True, db_index=True)

    class Meta(BaseUUIDModel.Meta):
        verbose_name = 'Empresa'
        verbose_name_plural = 'Empresas'
        ordering = ['nombre']

    def __str__(self) -> str:
        return str(self.nombre)
