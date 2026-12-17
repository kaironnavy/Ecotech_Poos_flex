"""Acceso a la tabla registro_horas."""
from dominio.estados import EstadoRegistro
from dominio.registro_horas import RegistroHoras
from persistencia.conexion import marcador, transaccion

# Columnas en el mismo orden que usa _a_registro()
COLUMNAS = (
    "id, empleado_id, proyecto_id, fecha, horas, descripcion, estado, "
    "ultima_decision, motivo_rechazo, revisado_por, fecha_decision"
)


def _a_registro(fila):
    """Convierte una fila de la BD en un objeto RegistroHoras."""
    (id_reg, empleado_id, proyecto_id, fecha, horas, descripcion, estado,
     ultima_decision, motivo, revisado_por, fecha_decision) = fila
    return RegistroHoras(
        empleado_id=empleado_id,
        proyecto_id=proyecto_id,
        fecha=str(fecha),         # MySQL devuelve date
        horas=float(horas),       # MySQL devuelve Decimal
        descripcion=descripcion,
        id=id_reg,
        estado=estado,
        ultima_decision=ultima_decision,
        motivo_rechazo=motivo,
        revisado_por=revisado_por,
        fecha_decision=str(fecha_decision) if fecha_decision else None,
    )


class RegistroHorasDAO:
    """Consultas SQL de los registros de horas."""
    @staticmethod
    def insertar(registro):
        """Guarda un registro nuevo. La FK (empleado_id, proyecto_id) exige la asignación."""
        m = marcador()
        sql = (
            "INSERT INTO registro_horas (empleado_id, proyecto_id, fecha, horas, descripcion, estado) "
            f"VALUES ({m}, {m}, {m}, {m}, {m}, {m})"
        )
        with transaccion() as cursor:
            cursor.execute(sql, (registro.empleado_id, registro.proyecto_id, registro.fecha,
                                 registro.horas, registro.descripcion, registro.estado))
            registro.id = cursor.lastrowid
        return registro

    @staticmethod
    def buscar_por_id(id_registro):
        """El registro con ese ID, o None si no existe."""
        sql = f"SELECT {COLUMNAS} FROM registro_horas WHERE id = {marcador()}"
        with transaccion() as cursor:
            cursor.execute(sql, (id_registro,))
            fila = cursor.fetchone()
        return _a_registro(fila) if fila else None

    @staticmethod
    def listar_por_empleado(empleado_id):
        """Solo los registros de ese empleado."""
        sql = f"SELECT {COLUMNAS} FROM registro_horas WHERE empleado_id = {marcador()} ORDER BY fecha, id"
        with transaccion() as cursor:
            cursor.execute(sql, (empleado_id,))
            return [_a_registro(fila) for fila in cursor.fetchall()]

    @staticmethod
    def listar_por_proyecto(proyecto_id, estado=None):
        """Registros de un proyecto; si se indica un estado, solo los de ese estado."""
        m = marcador()
        sql = f"SELECT {COLUMNAS} FROM registro_horas WHERE proyecto_id = {m}"
        parametros = [proyecto_id]
        if estado is not None:
            sql += f" AND estado = {m}"
            parametros.append(estado)
        with transaccion() as cursor:
            cursor.execute(sql + " ORDER BY fecha, id", tuple(parametros))
            return [_a_registro(fila) for fila in cursor.fetchall()]

    @staticmethod
    def contar_pendientes(proyecto_id):
        """Cuántos registros PENDIENTES tiene el proyecto (se revisa antes del cierre)."""
        m = marcador()
        sql = f"SELECT COUNT(*) FROM registro_horas WHERE proyecto_id = {m} AND estado = {m}"
        with transaccion() as cursor:
            cursor.execute(sql, (proyecto_id, EstadoRegistro.PENDIENTE))
            return cursor.fetchone()[0]

    @staticmethod
    def guardar_cambios(registro, estado_anterior):
        """Guarda estado + datos de la decisión en UNA sola sentencia.

        El 'AND estado = estado_anterior' asegura que nadie cambió el registro
        desde que se leyó. Retorna True si se actualizó la fila.
        """
        m = marcador()
        sql = (
            f"UPDATE registro_horas SET fecha = {m}, horas = {m}, descripcion = {m}, estado = {m}, "
            f"ultima_decision = {m}, motivo_rechazo = {m}, revisado_por = {m}, fecha_decision = {m} "
            f"WHERE id = {m} AND estado = {m}"
        )
        with transaccion() as cursor:
            cursor.execute(sql, (
                registro.fecha, registro.horas, registro.descripcion, registro.estado,
                registro.ultima_decision, registro.motivo_rechazo, registro.revisado_por,
                registro.fecha_decision, registro.id, estado_anterior,
            ))
            return cursor.rowcount == 1

    @staticmethod
    def eliminar(registro):
        """Borra el registro solo si sigue en el estado en que se leyó."""
        m = marcador()
        sql = f"DELETE FROM registro_horas WHERE id = {m} AND estado = {m}"
        with transaccion() as cursor:
            cursor.execute(sql, (registro.id, registro.estado))
            return cursor.rowcount == 1

    @staticmethod
    def horas_aprobadas_por_empleado(proyecto_id):
        """[(nombre, horas)] solo de registros APROBADOS: excluye pendientes y rechazados."""
        m = marcador()
        sql = (
            "SELECT e.nombre, SUM(r.horas) "
            "FROM registro_horas r JOIN empleado e ON e.id = r.empleado_id "
            f"WHERE r.proyecto_id = {m} AND r.estado = {m} "
            "GROUP BY e.id, e.nombre ORDER BY e.nombre"
        )
        with transaccion() as cursor:
            cursor.execute(sql, (proyecto_id, EstadoRegistro.APROBADO))
            return [(nombre, float(horas)) for nombre, horas in cursor.fetchall()]
