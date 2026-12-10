from django.contrib import admin
from .models import Empleado, RegistroAsistencia


@admin.register(Empleado)
class EmpleadoAdmin(admin.ModelAdmin):
    list_display = ('nombre_completo', 'numero_empleado', 'empresa', 'puesto', 'activo', 'created_at')
    list_filter = ('empresa', 'activo')
    search_fields = ('nombre', 'apellidos', 'numero_empleado', 'email')
    readonly_fields = ('id', 'pin_hash', 'created_at', 'updated_at')


@admin.register(RegistroAsistencia)
class RegistroAsistenciaAdmin(admin.ModelAdmin):
    list_display = ('empleado', 'empresa', 'tipo', 'timestamp_servidor', 'estatus_puntualidad', 'es_ajuste_manual')
    list_filter = ('empresa', 'tipo', 'estatus_puntualidad', 'es_ajuste_manual')
    search_fields = ('empleado__nombre', 'empleado__apellidos', 'empleado__numero_empleado')
    readonly_fields = ('id', 'timestamp_servidor', 'created_at', 'updated_at')
