"""Proceso 3: cierre de proyecto y resumen de horas aprobadas."""
from dominio.errores import ReglaNegocioError
from dominio.resumen_horas import ResumenHorasProyecto
from persistencia.proyecto_dao import ProyectoDAO
from persistencia.registro_horas_dao import RegistroHorasDAO
from servicios.permisos import exigir_admin
from servicios.proyectos import buscar_proyecto
from servicios.reloj import ahora


def cerrar_proyecto(usuario, proyecto_id):
    """Solo el admin cierra, y solo si el proyecto está activo y sin registros pendientes."""
    exigir_admin(usuario)
    proyecto = buscar_proyecto(proyecto_id)
    # Se cuentan los pendientes en la BD y el dominio decide si se puede cerrar
    pendientes = RegistroHorasDAO.contar_pendientes(proyecto_id)
    proyecto.cerrar(usuario["id"], pendientes, ahora())       # regla en el dominio
    if not ProyectoDAO.cerrar(proyecto):                       # respaldo en la BD
        raise ReglaNegocioError("No se pudo cerrar: el proyecto cambió (hay pendientes o ya está cerrado).")
    return proyecto


def resumen_horas(usuario, proyecto_id):
    """Disponible también con el proyecto cerrado: las consultas siguen."""
    exigir_admin(usuario)
    proyecto = buscar_proyecto(proyecto_id)
    # Solo se suman los registros APROBADOS
    filas = RegistroHorasDAO.horas_aprobadas_por_empleado(proyecto_id)
    return ResumenHorasProyecto(proyecto, filas)
