"""Pruebas automáticas de EcoTech: los 6 casos mínimos y lo que ya existía.

SQLite (por defecto, usa una BD temporal aparte):
    python -m unittest discover -s tests -v
MySQL (BD de prueba aparte, su nombre debe contener 'test'), en PowerShell:
    $env:DB_ENGINE="mysql"; $env:DB_NAME="ecotech_test"; python -m unittest discover -s tests -v
Las tablas se borran y se vuelven a crear en cada prueba: nunca usar la BD real.
"""
import os
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

# Configuración de prueba ANTES de importar la aplicación
if os.getenv("DB_ENGINE", "sqlite").lower() == "sqlite":
    os.environ["DB_ENGINE"] = "sqlite"
    os.environ["DB_NAME"] = os.path.join(tempfile.gettempdir(), "ecotech_test.db")
elif "test" not in os.getenv("DB_NAME", ""):
    sys.exit("Por seguridad, en MySQL DB_NAME debe contener 'test' (ej: ecotech_test).")

import requests  # noqa: E402

from dominio.empleado import Empleado  # noqa: E402
from dominio.errores import ReglaNegocioError  # noqa: E402
from dominio.estados import EstadoProyecto, EstadoRegistro  # noqa: E402
from dominio.indicador import Indicador  # noqa: E402
from dominio.proyecto import Proyecto  # noqa: E402
from persistencia.conexion import ERRORES_BD, obtener_motor, transaccion  # noqa: E402
from persistencia.crear_bd import borrar_tablas, columnas_de, crear_tablas  # noqa: E402
from persistencia.empleado_dao import EmpleadoDAO  # noqa: E402
from persistencia.indicador_dao import IndicadorDAO  # noqa: E402
from persistencia.proyecto_dao import ProyectoDAO  # noqa: E402
from persistencia.registro_horas_dao import RegistroHorasDAO  # noqa: E402
from persistencia.usuario_dao import UsuarioDAO  # noqa: E402
from servicios import cierre, horas, proyectos, revision  # noqa: E402
from servicios.autenticacion import autenticar, registrar_usuario  # noqa: E402
from servicios.indicadores import actualizar_uf  # noqa: E402

# Datos fijos de las pruebas (cuentas ficticias, no son las del .env)
CLAVE = "Prueba2026"
AYER = (date.today() - timedelta(days=1)).isoformat()
HOY = date.today().isoformat()


def foto_registros():
    """Copia completa de la tabla, para comprobar que 'la BD queda sin cambios'."""
    with transaccion() as cursor:
        cursor.execute("SELECT * FROM registro_horas ORDER BY id")
        return [tuple(str(valor) for valor in fila) for fila in cursor.fetchall()]


class BaseEcoTech(unittest.TestCase):
    """Datos ficticios: 1 administrador y 2 empleados asignados a un proyecto."""

    def setUp(self):
        # Cada prueba parte con la BD vacía, así no depende de las demás
        borrar_tablas()
        crear_tablas()
        emp_admin = EmpleadoDAO.insertar(Empleado("Admin Test", "admin@test.cl", "Calle Uno 123", 1000000, "2026-01-02"))
        emp_ana = EmpleadoDAO.insertar(Empleado("Ana Test", "ana@test.cl", "Calle Dos 456", 900000, "2026-02-03"))
        emp_luis = EmpleadoDAO.insertar(Empleado("Luis Test", "luis@test.cl", "Calle Tres 789", 900000, "2026-03-04"))
        registrar_usuario("admin.test", CLAVE, emp_admin.id, rol="admin")
        registrar_usuario("ana.test", CLAVE, emp_ana.id, rol="empleado")
        registrar_usuario("luis.test", CLAVE, emp_luis.id, rol="empleado")
        self.admin = autenticar("admin.test", CLAVE)
        self.ana = autenticar("ana.test", CLAVE)
        self.luis = autenticar("luis.test", CLAVE)
        self.proyecto = ProyectoDAO.insertar(Proyecto("Proyecto Test"))
        proyectos.asignar_empleado(self.admin, emp_ana.id, self.proyecto.id)
        proyectos.asignar_empleado(self.admin, emp_luis.id, self.proyecto.id)


class TestSeguridad(BaseEcoTech):
    """Contraseñas con bcrypt y login que no cae con inyección SQL."""
    def test_hash_bcrypt_y_login(self):
        cuenta = UsuarioDAO.buscar_por_nombre("ana.test")
        self.assertTrue(cuenta.password_hash.startswith("$2"))      # hash bcrypt
        self.assertNotIn(CLAVE, cuenta.password_hash)
        self.assertEqual(self.ana["rol"], "empleado")
        self.assertIsNone(autenticar("ana.test", "incorrecta"))

    def test_inyeccion_sql_no_inicia_sesion(self):
        try:
            sesion = autenticar("' OR '1'='1", "' OR '1'='1")
        except ValueError:
            sesion = None                                          # caracteres no permitidos
        self.assertIsNone(sesion)


class TestRegistroInicial(BaseEcoTech):
    """Un registro nuevo queda PENDIENTE; datos inválidos o sin asignación no se guardan."""
    def test_nuevo_registro_pendiente_y_validaciones(self):
        registro = horas.registrar_horas(self.ana, self.proyecto.id, HOY, 7.5, "Back-end")
        self.assertEqual(RegistroHorasDAO.buscar_por_id(registro.id).estado, EstadoRegistro.PENDIENTE)
        futuro = (date.today() + timedelta(days=2)).isoformat()
        for fecha, cantidad in ((AYER, 0), (AYER, -1), (AYER, 25), (futuro, 2), ("04-12-2026", 2)):
            with self.assertRaises(ValueError):
                horas.registrar_horas(self.ana, self.proyecto.id, fecha, cantidad)
        otro = ProyectoDAO.insertar(Proyecto("Proyecto No Asignado"))
        with self.assertRaises(PermissionError):
            horas.registrar_horas(self.ana, otro.id, AYER, 2)
        with self.assertRaises(PermissionError):
            horas.registrar_horas(self.admin, self.proyecto.id, AYER, 2)   # el admin no registra
        self.assertEqual(len(foto_registros()), 1)


class TestCaso1AccesoYPropietario(BaseEcoTech):
    """Caso 1: un empleado no aprueba ni modifica registros de otro."""
    def test_empleado_no_aprueba_ni_modifica_lo_ajeno(self):
        registro = horas.registrar_horas(self.ana, self.proyecto.id, AYER, 8, "Diseño")
        revision.rechazar(self.admin, registro.id, "Faltan detalles")
        antes = foto_registros()
        with self.assertRaises(PermissionError):
            revision.aprobar(self.luis, registro.id)
        with self.assertRaises(PermissionError):
            horas.corregir_y_reenviar(self.luis, registro.id, AYER, 1, "x")
        with self.assertRaises(PermissionError):
            horas.eliminar_registro(self.luis, registro.id)
        with self.assertRaises(PermissionError):
            cierre.cerrar_proyecto(self.ana, self.proyecto.id)
        self.assertEqual(antes, foto_registros())                    # BD sin cambios

    def test_solo_ve_sus_registros(self):
        horas.registrar_horas(self.ana, self.proyecto.id, AYER, 3)
        horas.registrar_horas(self.luis, self.proyecto.id, AYER, 4)
        propios = horas.mis_registros(self.ana)
        self.assertEqual(len(propios), 1)
        self.assertEqual(propios[0].empleado_id, self.ana["empleado_id"])


class TestCaso2RechazoYCorreccion(BaseEcoTech):
    """Caso 2: rechazo con motivo obligatorio y corrección que vuelve a PENDIENTE."""
    def test_motivo_obligatorio_y_reenvio_pendiente(self):
        registro = horas.registrar_horas(self.ana, self.proyecto.id, AYER, 9)
        with self.assertRaises(ValueError):
            revision.rechazar(self.admin, registro.id, "   ")
        self.assertEqual(RegistroHorasDAO.buscar_por_id(registro.id).estado, EstadoRegistro.PENDIENTE)

        revision.rechazar(self.admin, registro.id, "Horas exceden lo planificado")
        guardado = RegistroHorasDAO.buscar_por_id(registro.id)
        self.assertEqual(guardado.estado, EstadoRegistro.RECHAZADO)
        self.assertEqual(guardado.motivo_rechazo, "Horas exceden lo planificado")
        self.assertEqual(guardado.revisado_por, self.admin["id"])

        horas.corregir_y_reenviar(self.ana, registro.id, AYER, 6, "Corregido")
        guardado = RegistroHorasDAO.buscar_por_id(registro.id)
        self.assertEqual(guardado.estado, EstadoRegistro.PENDIENTE)
        self.assertEqual(guardado.horas, 6)
        self.assertEqual(guardado.ultima_decision, EstadoRegistro.RECHAZADO)   # se conserva

    def test_no_se_corrige_un_pendiente(self):
        registro = horas.registrar_horas(self.ana, self.proyecto.id, AYER, 2)
        with self.assertRaises(ReglaNegocioError):
            horas.corregir_y_reenviar(self.ana, registro.id, AYER, 3, "")


class TestCaso3RegistroAprobado(BaseEcoTech):
    """Caso 3: un registro aprobado no se modifica, no se elimina ni se rechaza."""
    def test_empleado_no_modifica_aprobado(self):
        registro = horas.registrar_horas(self.ana, self.proyecto.id, AYER, 5)
        revision.aprobar(self.admin, registro.id)
        antes = foto_registros()
        with self.assertRaises(ReglaNegocioError):
            horas.corregir_y_reenviar(self.ana, registro.id, AYER, 8, "cambio")
        with self.assertRaises(ReglaNegocioError):
            horas.eliminar_registro(self.ana, registro.id)
        with self.assertRaises(ReglaNegocioError):
            revision.rechazar(self.admin, registro.id, "Cambio de opinión")
        self.assertEqual(antes, foto_registros())
        guardado = RegistroHorasDAO.buscar_por_id(registro.id)
        self.assertEqual((guardado.estado, guardado.revisado_por), (EstadoRegistro.APROBADO, self.admin["id"]))
        self.assertIsNotNone(guardado.fecha_decision)


class TestCaso4ProyectoConPendientes(BaseEcoTech):
    """Caso 4: no se cierra un proyecto con registros pendientes."""
    def test_cierre_rechazado_con_pendientes(self):
        horas.registrar_horas(self.ana, self.proyecto.id, AYER, 4)
        with self.assertRaises(ReglaNegocioError):
            cierre.cerrar_proyecto(self.admin, self.proyecto.id)
        self.assertEqual(ProyectoDAO.buscar_por_id(self.proyecto.id).estado, EstadoProyecto.ACTIVO)


class TestCaso5ResumenYCierre(BaseEcoTech):
    """Caso 5: el resumen suma solo horas aprobadas y el proyecto se cierra."""
    def test_sin_aprobadas_total_cero(self):
        self.assertEqual(cierre.resumen_horas(self.admin, self.proyecto.id).total, 0)

    def test_suma_solo_aprobadas_y_cierra(self):
        a1 = horas.registrar_horas(self.ana, self.proyecto.id, AYER, 8)
        a2 = horas.registrar_horas(self.ana, self.proyecto.id, HOY, 2.5)
        l1 = horas.registrar_horas(self.luis, self.proyecto.id, AYER, 6)
        rechazado = horas.registrar_horas(self.luis, self.proyecto.id, HOY, 10)
        for registro in (a1, a2, l1):
            revision.aprobar(self.admin, registro.id)
        revision.rechazar(self.admin, rechazado.id, "No corresponde al proyecto")
        cierre.cerrar_proyecto(self.admin, self.proyecto.id)       # hay un rechazado, 0 pendientes
        resumen = cierre.resumen_horas(self.admin, self.proyecto.id)
        self.assertEqual(dict(resumen.filas), {"Ana Test": 10.5, "Luis Test": 6.0})
        self.assertEqual(resumen.total, 16.5)


class TestCaso6DespuesDelCierre(BaseEcoTech):
    """Caso 6: proyecto cerrado sin cambios y datos recuperados desde la BD."""
    def test_bloqueos_y_recuperacion_tras_reinicio(self):
        aprobado = horas.registrar_horas(self.ana, self.proyecto.id, AYER, 8)
        rechazado = horas.registrar_horas(self.luis, self.proyecto.id, AYER, 3)
        revision.aprobar(self.admin, aprobado.id)
        revision.rechazar(self.admin, rechazado.id, "Fecha incorrecta")
        cierre.cerrar_proyecto(self.admin, self.proyecto.id)
        antes = foto_registros()

        bloqueadas = [
            lambda: horas.registrar_horas(self.ana, self.proyecto.id, AYER, 1),                 # alta
            lambda: horas.corregir_y_reenviar(self.luis, rechazado.id, AYER, 2, "tarde"),      # corrección
            lambda: horas.eliminar_registro(self.luis, rechazado.id),                          # eliminación
            lambda: cierre.cerrar_proyecto(self.admin, self.proyecto.id),                      # ya cerrado
        ]
        for operacion in bloqueadas:
            with self.assertRaises(ReglaNegocioError):
                operacion()
        self.assertEqual(antes, foto_registros())

        # "Reinicio": no se reutiliza ningún objeto en memoria, todo se lee de la BD
        proyecto = ProyectoDAO.buscar_por_id(self.proyecto.id)
        self.assertEqual(proyecto.estado, EstadoProyecto.CERRADO)
        self.assertEqual(proyecto.cerrado_por, self.admin["id"])
        self.assertIsNotNone(proyecto.fecha_cierre)
        self.assertEqual(RegistroHorasDAO.buscar_por_id(rechazado.id).motivo_rechazo, "Fecha incorrecta")
        self.assertEqual(cierre.resumen_horas(self.admin, self.proyecto.id).total, 8.0)
        self.assertEqual(len(horas.mis_registros(self.luis)), 1)       # las consultas siguen


class TestMenusHeredados(BaseEcoTech):
    """Opciones que ya existían, ahora respetando el cierre y las claves foráneas."""
    def test_proyecto_cerrado_no_se_renombra_elimina_ni_asigna(self):
        cierre.cerrar_proyecto(self.admin, self.proyecto.id)
        nuevo = EmpleadoDAO.insertar(Empleado("Nuevo Test", "nuevo@test.cl", "Calle Cuatro 10", 800000, "2026-04-05"))
        for operacion in (
            lambda: proyectos.renombrar_proyecto(self.admin, self.proyecto.id, "Otro nombre"),
            lambda: proyectos.eliminar_proyecto(self.admin, self.proyecto.id),
            lambda: proyectos.asignar_empleado(self.admin, nuevo.id, self.proyecto.id),
        ):
            with self.assertRaises(ReglaNegocioError):
                operacion()
        self.assertEqual(ProyectoDAO.buscar_por_id(self.proyecto.id).nombre, "Proyecto Test")

    def test_empleado_con_cuenta_no_se_borra(self):
        """Corrección de la versión base: antes quedaba una cuenta huérfana en SQLite."""
        with self.assertRaises(ERRORES_BD):
            EmpleadoDAO.eliminar(self.ana["empleado_id"])
        self.assertIsNotNone(EmpleadoDAO.buscar_por_id(self.ana["empleado_id"]))


class TestApiConRespaldoLocal(BaseEcoTech):
    """Si la API de la UF falla se usa el último valor guardado."""
    def test_si_la_api_falla_se_usa_el_ultimo_valor_guardado(self):
        IndicadorDAO.guardar(Indicador("uf", "2026-12-01", 39000.5))
        # patch reemplaza la llamada a la API para simular la falla sin usar internet
        with patch("servicios.indicadores.obtener_uf", side_effect=requests.ConnectionError()):
            indicador, origen = actualizar_uf(self.admin)
        self.assertEqual(origen, "respaldo")
        self.assertEqual(indicador.valor, 39000.5)

    def test_si_la_api_responde_se_guarda_localmente(self):
        with patch("servicios.indicadores.obtener_uf", return_value=Indicador("uf", "2026-12-08", 39100.0)):
            indicador, origen = actualizar_uf(self.admin)
        self.assertEqual(origen, "api")
        self.assertEqual(IndicadorDAO.ultimo("uf").valor, 39100.0)


class TestMigracionDesdeVersionAnterior(unittest.TestCase):
    """Una BD creada con la versión base (proyecto sin estado) se actualiza sin perder datos."""

    def test_agrega_columnas_y_conserva_proyectos(self):
        borrar_tablas()
        auto = "AUTOINCREMENT" if obtener_motor() == "sqlite" else "AUTO_INCREMENT"
        tipo_id = "INTEGER" if obtener_motor() == "sqlite" else "INT"
        with transaccion() as cursor:
            cursor.execute(f"CREATE TABLE proyecto (id {tipo_id} PRIMARY KEY {auto}, nombre VARCHAR(100) NOT NULL)")
            cursor.execute("INSERT INTO proyecto (nombre) VALUES ('Proyecto Antiguo')")
        crear_tablas()
        with transaccion() as cursor:
            self.assertTrue({"estado", "cerrado_por", "fecha_cierre"} <= columnas_de(cursor, "proyecto"))
        antiguo = ProyectoDAO.listar()[0]
        self.assertEqual((antiguo.nombre, antiguo.estado), ("Proyecto Antiguo", EstadoProyecto.ACTIVO))


if __name__ == "__main__":
    unittest.main(verbosity=2)
