"""Acceso a la tabla asignacion."""
from persistencia.conexion import marcador, transaccion


class AsignacionDAO:
    """Consultas SQL de las asignaciones de empleados a proyectos."""
    @staticmethod
    def insertar(asignacion):
        """Guarda la asignación. La PK (empleado_id, proyecto_id) no permite duplicados."""
        # Marcador ? o %s según el motor: los valores van como parámetros
        m = marcador()
        sql = f"INSERT INTO asignacion (empleado_id, proyecto_id) VALUES ({m}, {m})"
        with transaccion() as cursor:
            cursor.execute(sql, (asignacion.empleado_id, asignacion.proyecto_id))
        return asignacion

    @staticmethod
    def existe(empleado_id, proyecto_id):
        """True si el empleado ya está asignado a ese proyecto."""
        m = marcador()
        sql = f"SELECT 1 FROM asignacion WHERE empleado_id = {m} AND proyecto_id = {m}"
        with transaccion() as cursor:
            cursor.execute(sql, (empleado_id, proyecto_id))
            return cursor.fetchone() is not None

    @staticmethod
    def proyectos_de(empleado_id):
        """IDs de los proyectos a los que está asignado un empleado."""
        m = marcador()
        sql = f"SELECT proyecto_id FROM asignacion WHERE empleado_id = {m} ORDER BY proyecto_id"
        with transaccion() as cursor:
            cursor.execute(sql, (empleado_id,))
            return [fila[0] for fila in cursor.fetchall()]

    @staticmethod
    def empleados_de(proyecto_id):
        """(id, nombre) de los empleados asignados a un proyecto."""
        m = marcador()
        sql = (
            "SELECT e.id, e.nombre FROM asignacion a JOIN empleado e ON e.id = a.empleado_id "
            f"WHERE a.proyecto_id = {m} ORDER BY e.id"
        )
        with transaccion() as cursor:
            cursor.execute(sql, (proyecto_id,))
            return cursor.fetchall()
