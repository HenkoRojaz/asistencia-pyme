# Asistencia PyME 🏢⚡

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-5.x-green.svg)](https://www.djangoproject.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-blue.svg)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED.svg)](https://www.docker.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Plataforma SaaS multi-tenant de control de asistencia, puntualidad y gestión de personal diseñada específicamente para PyMEs y optimización operativa municipal. 

Desarrollada con arquitectura robusta en **Python / Django**, diseñada bajo principios de seguridad de grado financiero (hashing criptográfico de credenciales, sellos de tiempo inmutables en servidor) y lista para producción en contenedores Docker.

---

## 🚀 Características Principales

- **Arquitectura Multi-Tenant:** Aislamiento estricto de datos por empresa/cliente, garantizando privacidad y cumplimiento normativo de protección de datos.
- **Autenticación Segura por PIN:** Almacenamiento de credenciales mediante hashing criptográfico robusto (`PBKDF2/bcrypt`), eliminando vulnerabilidades en terminales y puntos de checado.
- **Trazabilidad Antifraude:** Sello de tiempo estricto generado directamente en el servidor (UTC), evitando manipulaciones de reloj en dispositivos clientes.
- **Cálculo Automático de Puntualidad:** Clasificación dinámica de entradas, retardos, salidas anticipadas y turnos operativos con base en políticas configurables por tenant.
- **API & Kioscos Web:** Interfaz ligera optimizada para tablets, kioscos táctiles y dispositivos móviles de checado.

---

## 🛠️ Stack Tecnológico

- **Backend:** Python 3.12, Django 5.x, Django REST Framework
- **Base de Datos:** PostgreSQL 15+ (con índices optimizados y restricciones de unicidad por tenant)
- **Infraestructura:** Docker, Docker Compose, Nginx, Gunicorn
- **Seguridad:** Control de acceso basado en roles (RBAC), gestión segura de variables de entorno y protección contra ataques comunes web (OWASP Top 10).

---

## 📂 Estructura del Proyecto

```text
saas-asistencia/
├── apps/
│   ├── core/           # Modelos base, utilidades y mixins multi-tenant
│   ├── empresas/       # Gestión de tenants, marcas blancas y políticas
│   ├── asistencia/     # Empleados, registros de checado, validación de PIN
│   └── usuarios/       # Control de usuarios administrativos y permisos
├── config/             # Configuración central de Django (settings, urls, wsgi)
├── docker-compose.yml  # Orquestación de servicios (App + DB)
├── requirements.txt    # Dependencias de Python fijas y auditadas
└── manage.py           # Utilidad de gestión de Django
```

---

## ⚙️ Despliegue y Ejecución Rápida

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/HenkoRojaz/asistencia-pyme.git
   cd asistencia-pyme
   ```

2. **Configurar el entorno:**
   Copia el archivo de ejemplo `.env.example` a `.env` y ajusta las credenciales de base de datos y variables de producción.

3. **Levantar contenedores con Docker:**
   ```bash
   docker-compose up -d --build
   ```

4. **Ejecutar migraciones y crear superusuario:**
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

---

## 📄 Licencia

Este proyecto está bajo la licencia MIT. Diseñado y desarrollado con orgullo en San Luis Potosí, México.
