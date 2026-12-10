from django.contrib import admin
from .models import Empresa


@admin.register(Empresa)
class EmpresaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'slug', 'timezone', 'tolerancia_minutos', 'requiere_foto', 'activa', 'created_at')
    list_filter = ('activa', 'requiere_foto', 'requiere_ubicacion')
    search_fields = ('nombre', 'slug', 'rfc')
    prepopulated_fields = {'slug': ('nombre',)}
