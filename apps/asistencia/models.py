import datetime
from django.db import models
from django.contrib.auth.hashers import make_password, check_password
from apps.core.models import TenantModel


class Empleado(TenantModel):
    """
    Colaborador registrado en una empresa cliente.
    El PIN se almacena cifrado con hash criptográfico para seguridad física del kiosco.
    """
    nombre = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    numero_empleado = models.CharField(max_length=50, blank=True, default='', help_text="Código interno de nómina/credencial")
    puesto = models.CharField(max_length=100, blank=True, default='')
    email = models.EmailField(blank=True, default='')
    telefono = models.CharField(max_length=20, blank=True, default='')

    # Seguridad: PIN de 4-6 dígitos almacenado como hash, nunca en texto plano
    pin_hash = models.CharField(max_length=128, help_text="Hash criptográfico del PIN de checada")

    # Horario esperado para cálculo de puntualidad y retardos
    hora_entrada_esperada = models.TimeField(default=datetime.time(8, 0))
    hora_salida_esperada = models.TimeField(default=datetime.time(17, 0))

    activo = models.BooleanField(default=True, db_index=True)

    class Meta(TenantModel.Meta):
        verbose_name = 'Empleado'
        verbose_name_plural = 'Empleados'
        ordering = ['apellidos', 'nombre']
        constraints = [
            models.UniqueConstraint(
                fields=['empresa', 'numero_empleado'],
                condition=~models.Q(numero_empleado=''),
                name='unique_empresa_numero_empleado'
            )
        ]
        indexes = [
            models.Index(fields=['empresa', 'activo']),
        ]

    @property
    def nombre_completo(self) -> str:
        return f"{self.nombre} {self.apellidos}".strip()

    def set_pin(self, raw_pin: str) -> None:
        """Genera y almacena el hash del PIN."""
        self.pin_hash = make_password(str(raw_pin))

    def check_pin(self, raw_pin: str) -> bool:
        """Valida si el PIN introducido coincide con el hash almacenado."""
        return check_password(str(raw_pin), self.pin_hash)

    def __str__(self) -> str:
        return f"{self.nombre_completo} ({self.puesto or 'Sin puesto'})"


class RegistroAsistencia(TenantModel):
    """
    Sello de tiempo y evidencia de checada.
    Inmutable por defecto: toda edición humana queda registrada con trazabilidad de auditoría.
    """
    TIPO_ENTRADA = 'ENTRADA'
    TIPO_SALIDA = 'SALIDA'
    TIPO_COMIDA_SALIDA = 'COMIDA_SALIDA'
    TIPO_COMIDA_ENTRADA = 'COMIDA_ENTRADA'

    TIPOS_REGISTRO = [
        (TIPO_ENTRADA, 'Entrada de Turno'),
        (TIPO_SALIDA, 'Salida de Turno'),
        (TIPO_COMIDA_SALIDA, 'Salida a Comida'),
        (TIPO_COMIDA_ENTRADA, 'Regreso de Comida'),
    ]

    ESTATUS_A_TIEMPO = 'A_TIEMPO'
    ESTATUS_RETARDO = 'RETARDO'
    ESTATUS_ANTICIPADO = 'ANTICIPADO'
    ESTATUS_FUERA_DE_TURNO = 'FUERA_DE_TURNO'

    ESTATUS_PUNTUALIDAD = [
        (ESTATUS_A_TIEMPO, 'A tiempo'),
        (ESTATUS_RETARDO, 'Retardo'),
        (ESTATUS_ANTICIPADO, 'Salida anticipada'),
        (ESTATUS_FUERA_DE_TURNO, 'Fuera de horario'),
    ]

    empleado = models.ForeignKey(
        Empleado,
        on_delete=models.CASCADE,
        related_name='registros_asistencia',
        db_index=True,
    )
    tipo = models.CharField(max_length=20, choices=TIPOS_REGISTRO, db_index=True)

    # Sello de tiempo estricto del servidor en UTC (Anti-trampas por manipulación de reloj del cliente)
    timestamp_servidor = models.DateTimeField(auto_now_add=True, db_index=True)

    estatus_puntualidad = models.CharField(
        max_length=20,
        choices=ESTATUS_PUNTUALIDAD,
        default=ESTATUS_A_TIEMPO,
        db_index=True
    )
    minutos_diferencia = models.IntegerField(
        default=0,
        help_text="Minutos de diferencia contra horario oficial (+ retardo, - previo)"
    )

    # Evidencia física y perimetral
    latitud = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitud = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    foto_url = models.URLField(max_length=500, blank=True, default='')
    ip_origen = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=255, blank=True, default='')

    # Bitácora de Auditoría (LFT / Inmutabilidad)
    es_ajuste_manual = models.BooleanField(
        default=False,
        help_text="True si este registro fue creado o editado manualmente por un administrador"
    )
    ajustado_por = models.ForeignKey(
        'usuarios.Usuario',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='ajustes_asistencia_realizados'
    )
    motivo_ajuste = models.TextField(blank=True, default='', help_text="Justificación obligatoria para la auditoría de STPS")
    fecha_hora_ajuste = models.DateTimeField(null=True, blank=True)

    class Meta(TenantModel.Meta):
        verbose_name = 'Registro de Asistencia'
        verbose_name_plural = 'Registros de Asistencia'
        ordering = ['-timestamp_servidor']
        indexes = [
            models.Index(fields=['empresa', 'timestamp_servidor']),
            models.Index(fields=['empleado', 'timestamp_servidor']),
            models.Index(fields=['empresa', 'tipo', 'timestamp_servidor']),
        ]

    def __str__(self) -> str:
        return f"{self.empleado} - {self.tipo} @ {self.timestamp_servidor}"
