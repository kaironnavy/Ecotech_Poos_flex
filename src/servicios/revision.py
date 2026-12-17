"""Proceso 2, parte del administrador: aprobar o rechazar registros de horas."""
from dominio.errores import ReglaNegocioError
from dominio.estados import EstadoRegistro
from persistencia.registro_horas_dao import RegistroHorasDAO
from servicios.permisos import exigir_admin
from servicios.proyectos import buscar_proyecto
from servicios.reloj import ahora


def _registro_revisable(usuario, registro_id):
    """Validaciones comunes de aprobar y rechazar."""
    exigir_admin(usuario)                                     # 1) rol
    registro = RegistroHorasDAO.buscar_por_id(registro_id)
    if registro is None:
        raise LookupError("No existe un registro con ese ID.")
    buscar_proyecto(registro.proyecto_id).verificar_activo()  # 2) proyecto activo
    return registro                                           # 3) el estado lo valida el dominio


def pendientes(usuario, proyecto_id):
    """Registros PENDIENTES de un proyecto."""
    exigir_admin(usuario)
    buscar_proyecto(proyecto_id)
    return RegistroHorasDAO.listar_por_proyecto(proyecto_id, EstadoRegistro.PENDIENTE)


def registros_del_proyecto(usuario, proyecto_id):
    """Todos los registros de un proyecto, con su estado."""
    exigir_admin(usuario)
    buscar_proyecto(proyecto_id)
    return RegistroHorasDAO.listar_por_proyecto(proyecto_id)


def aprobar(usuario, registro_id):
    """Aprueba un registro pendiente y guarda quién lo aprobó y cuándo."""
    registro = _registro_revisable(usuario, registro_id)
    registro.aprobar(usuario["id"], ahora())
    # El UPDATE exige que siga PENDIENTE en la BD; si no, no guarda nada
    if not RegistroHorasDAO.guardar_cambios(registro, EstadoRegistro.PENDIENTE):
        raise ReglaNegocioError("El registro ya no estaba pendiente; no se guardó.")
    return registro


def rechazar(usuario, registro_id, motivo):
    """Rechaza un registro pendiente. El motivo es obligatorio."""
    registro = _registro_revisable(usuario, registro_id)
    registro.rechazar(usuario["id"], motivo, ahora())         # exige motivo
    if not RegistroHorasDAO.guardar_cambios(registro, EstadoRegistro.PENDIENTE):
        raise ReglaNegocioError("El registro ya no estaba pendiente; no se guardó.")
    return registro
