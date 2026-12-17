"""Proceso 2, parte del empleado: registrar horas, ver sus registros, corregir
los rechazados y eliminar los que no están aprobados.
"""
from dominio.errores import ReglaNegocioError
from dominio.registro_horas import RegistroHoras
from persistencia.asignacion_dao import AsignacionDAO
from persistencia.proyecto_dao import ProyectoDAO
from persistencia.registro_horas_dao import RegistroHorasDAO
from servicios.permisos import exigir_empleado, exigir_propietario, exigir_sesion
from servicios.proyectos import buscar_proyecto


def _registro_propio(usuario, registro_id):
    """Busca el registro y comprueba que pertenezca al empleado de la sesión."""
    registro = RegistroHorasDAO.buscar_por_id(registro_id)
    if registro is None:
        raise LookupError("No existe un registro con ese ID.")
    exigir_propietario(usuario, registro.empleado_id)
    return registro


def mis_proyectos(usuario):
    """Proyectos donde está asignado el empleado de la sesión."""
    exigir_empleado(usuario)
    ids = AsignacionDAO.proyectos_de(usuario["empleado_id"])
    return [ProyectoDAO.buscar_por_id(id_proyecto) for id_proyecto in ids]


def registrar_horas(usuario, proyecto_id, fecha, horas, descripcion=""):
    """Registra horas del empleado de la sesión. El registro queda PENDIENTE."""
    exigir_empleado(usuario)                                  # 1) rol
    proyecto = buscar_proyecto(proyecto_id)
    proyecto.verificar_activo()                               # 2) proyecto activo
    if not AsignacionDAO.existe(usuario["empleado_id"], proyecto_id):
        raise PermissionError("No está asignado a ese proyecto.")   # 3) asignación
    # 4) datos: el constructor valida fecha, horas y descripción; nace PENDIENTE
    registro = RegistroHoras(usuario["empleado_id"], proyecto_id, fecha, horas, descripcion)
    return RegistroHorasDAO.insertar(registro)


def mis_registros(usuario):
    """El empleado solo ve sus registros: el filtro es el empleado de la sesión."""
    exigir_sesion(usuario)
    return RegistroHorasDAO.listar_por_empleado(usuario["empleado_id"])


def corregir_y_reenviar(usuario, registro_id, fecha, horas, descripcion):
    """Corrige un registro propio que fue rechazado y lo deja PENDIENTE otra vez."""
    exigir_empleado(usuario)
    registro = _registro_propio(usuario, registro_id)
    buscar_proyecto(registro.proyecto_id).verificar_activo()
    # Se guarda el estado leído: el UPDATE solo se aplica si no cambió entremedio
    estado_anterior = registro.estado
    registro.corregir_y_reenviar(fecha, horas, descripcion)   # exige RECHAZADO
    if not RegistroHorasDAO.guardar_cambios(registro, estado_anterior):
        raise ReglaNegocioError("El registro cambió mientras se editaba; no se guardó.")
    return registro


def eliminar_registro(usuario, registro_id):
    """Elimina un registro propio que no esté aprobado."""
    exigir_empleado(usuario)
    registro = _registro_propio(usuario, registro_id)
    buscar_proyecto(registro.proyecto_id).verificar_activo()
    registro.verificar_eliminable()                           # aprobado no se elimina
    if not RegistroHorasDAO.eliminar(registro):
        raise ReglaNegocioError("El registro cambió mientras se eliminaba; no se eliminó.")
