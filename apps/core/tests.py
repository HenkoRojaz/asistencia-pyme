from django.test import TestCase
from apps.empresas.models import Empresa
from apps.asistencia.models import Empleado, RegistroAsistencia


class MultiTenantIsolationTestCase(TestCase):
    def setUp(self):
        # 1. Crear dos empresas independientes (Tenants)
        self.empresa_a = Empresa.objects.create(
            nombre="Tacos El Potosino",
            slug="tacos-el-potosino",
            rfc="TEP200101XYZ"
        )
        self.empresa_b = Empresa.objects.create(
            nombre="Taller Mecánico Central",
            slug="taller-mecanico-central",
            rfc="TMC200101ABC"
        )

        # 2. Crear empleados en cada empresa
        self.emp_a1 = Empleado.objects.create(
            empresa=self.empresa_a,
            nombre="Juan",
            apellidos="Pérez",
            numero_empleado="EMP-001"
        )
        self.emp_a1.set_pin("1234")
        self.emp_a1.save()

        self.emp_b1 = Empleado.objects.create(
            empresa=self.empresa_b,
            nombre="Carlos",
            apellidos="Gómez",
            numero_empleado="EMP-001"  # Mismo número interno, pero en otra empresa
        )
        self.emp_b1.set_pin("5678")
        self.emp_b1.save()

    def test_tenant_manager_isolation(self):
        """Verifica que for_tenant(empresa) aísle estrictamente los registros."""
        empleados_a = Empleado.objects.for_tenant(self.empresa_a)
        empleados_b = Empleado.objects.for_tenant(self.empresa_b)

        # Empresa A solo ve a Juan
        self.assertEqual(empleados_a.count(), 1)
        self.assertEqual(empleados_a.first().nombre, "Juan")
        self.assertNotIn(self.emp_b1, empleados_a)

        # Empresa B solo ve a Carlos
        self.assertEqual(empleados_b.count(), 1)
        self.assertEqual(empleados_b.first().nombre, "Carlos")
        self.assertNotIn(self.emp_a1, empleados_b)

        # Si empresa es None, no devuelve nada (evita fugas por defecto)
        self.assertEqual(Empleado.objects.for_tenant(None).count(), 0)

    def test_pin_security_hashing(self):
        """Verifica que el PIN nunca se guarde en texto plano y se valide con hash."""
        self.assertNotEqual(self.emp_a1.pin_hash, "1234")
        self.assertTrue(self.emp_a1.check_pin("1234"))
        self.assertFalse(self.emp_a1.check_pin("9999"))

    def test_registro_asistencia_tenant_isolation(self):
        """Verifica que las checadas queden ligadas y filtradas por empresa."""
        reg_a = RegistroAsistencia.objects.create(
            empresa=self.empresa_a,
            empleado=self.emp_a1,
            tipo=RegistroAsistencia.TIPO_ENTRADA
        )
        reg_b = RegistroAsistencia.objects.create(
            empresa=self.empresa_b,
            empleado=self.emp_b1,
            tipo=RegistroAsistencia.TIPO_ENTRADA
        )

        registros_a = RegistroAsistencia.objects.for_tenant(self.empresa_a)
        self.assertEqual(registros_a.count(), 1)
        self.assertEqual(registros_a.first().id, reg_a.id)
        self.assertNotIn(reg_b, registros_a)
