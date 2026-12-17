"""Acceso a la tabla proyecto."""
from dominio.estados import EstadoProyecto, EstadoRegistro
from dominio.proyecto import Proyecto
from persistencia.conexion import abrir_conexion, obtener_motor, transaccion

# Columnas que se leen siempre, en este orden
COLUMNAS = "id, nombre, estado, cerrado_por, fecha_cierre"


def _a_proyecto(fila):
    """Convierte una fila de la BD en un objeto Proyecto."""
    id_proy, nombre, estado, cerrado_por, fecha_cierre = fila
    return Proyecto(
        nombre=nombre,
        id=id_proy,
        estado=estado,
        cerrado_por=cerrado_por,
        fecha_cierre=str(fecha_cierre) if fecha_cierre else None,
    )


class ProyectoDAO:
    """Consultas SQL de proyectos."""
    @staticmethod
    def insertar(proyecto):
        """Guarda un proyecto nuevo; la BD lo deja ACTIVO por defecto."""
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"""
        INSERT INTO proyecto (nombre)
        VALUES ({marcador})
        """
        # Rollback y cierre de la conexión aunque la sentencia falle
        with transaccion() as cursor:
            cursor.execute(sql, (proyecto.nombre,))
            proyecto.id = cursor.lastrowid
            return proyecto

    @staticmethod
    def listar():
        """Todos los proyectos con su estado."""
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        sql = f"SELECT {COLUMNAS} FROM proyecto ORDER BY id"
        cursor.execute(sql)
        filas = cursor.fetchall()
        proyectos = [_a_proyecto(fila) for fila in filas]
        conexion.close()
        return proyectos

    @staticmethod
    def buscar_por_id(id_proyecto):
        """El proyecto con ese ID, o None si no existe."""
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"SELECT {COLUMNAS} FROM proyecto WHERE id = {marcador}"
        cursor.execute(sql, (id_proyecto,))
        fila = cursor.fetchone()
        conexion.close()
        if fila is None:
            return None
        return _a_proyecto(fila)

    @staticmethod
    def actualizar(proyecto):
        """Solo actualiza proyectos ACTIVOS (protección del cierre también en la BD)."""
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = (
            f"UPDATE proyecto SET nombre = {marcador} "
            f"WHERE id = {marcador} AND estado = {marcador}"
        )
        # Rollback y cierre de la conexión aunque la sentencia falle
        with transaccion() as cursor:
            cursor.execute(sql, (proyecto.nombre, proyecto.id, EstadoProyecto.ACTIVO))
            filas = cursor.rowcount
            return filas

    @staticmethod
    def eliminar(id_proyecto):
        """Solo elimina proyectos ACTIVOS: los datos de un proyecto cerrado se conservan."""
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"DELETE FROM proyecto WHERE id = {marcador} AND estado = {marcador}"
        # Rollback y cierre de la conexión aunque la sentencia falle
        with transaccion() as cursor:
            cursor.execute(sql, (id_proyecto, EstadoProyecto.ACTIVO))
            filas = cursor.rowcount
            return filas

    @staticmethod
    def cerrar(proyecto):
        """Guarda el cierre con un UPDATE condicionado.

        Aunque el servicio ya contó los pendientes, el WHERE vuelve a exigir
        que el proyecto siga ACTIVO y SIN pendientes en el momento de guardar.
        Retorna True si se cerró (1 fila) o False si no se actualizó nada.
        """
        m = "?" if obtener_motor() == "sqlite" else "%s"
        sql = (
            f"UPDATE proyecto SET estado = {m}, cerrado_por = {m}, fecha_cierre = {m} "
            f"WHERE id = {m} AND estado = {m} AND NOT EXISTS ("
            f"SELECT 1 FROM registro_horas WHERE proyecto_id = {m} AND estado = {m})"
        )
        with transaccion() as cursor:
            cursor.execute(sql, (
                EstadoProyecto.CERRADO, proyecto.cerrado_por, proyecto.fecha_cierre,
                proyecto.id, EstadoProyecto.ACTIVO,
                proyecto.id, EstadoRegistro.PENDIENTE,
            ))
            return cursor.rowcount == 1
