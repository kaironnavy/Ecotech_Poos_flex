"""Proceso 1: administración de proyectos y asignación de empleados.

El CRUD de proyectos viene de la versión anterior. Se agregó la asignación
de empleados y la protección del cierre: un proyecto cerrado no se renombra,
no se elimina y no recibe nuevas asignaciones.
"""
from dominio.asignacion import Asignacion
from dominio.errores import ReglaNegocioError
from persistencia.asignacion_dao import AsignacionDAO
from persistencia.empleado_dao import EmpleadoDAO
from persistencia.proyecto_dao import ProyectoDAO
from persistencia.usuario_dao import UsuarioDAO
from servicios.permisos import exigir_admin


def buscar_proyecto(proyecto_id):
    """Busca el proyecto; si no existe lanza LookupError."""
    proyecto = ProyectoDAO.buscar_por_id(proyecto_id)
    if proyecto is None:
        raise LookupError("No existe un proyecto con ese ID.")
    return proyecto


def asignar_empleado(usuario, empleado_id, proyecto_id):
    """El admin asigna un empleado a un proyecto activo, sin repetir asignaciones."""
    exigir_admin(usuario)
    proyecto = buscar_proyecto(proyecto_id)
    proyecto.verificar_activo()
    if EmpleadoDAO.buscar_por_id(empleado_id) is None:
        raise LookupError("No existe un empleado con ese ID.")
    if AsignacionDAO.existe(empleado_id, proyecto_id):
        raise ReglaNegocioError("El empleado ya está asignado a ese proyecto.")
    return AsignacionDAO.insertar(Asignacion(empleado_id, proyecto_id))


def empleados_asignados(usuario, proyecto_id):
    """Lista (id, nombre) de los empleados asignados al proyecto."""
    exigir_admin(usuario)
    buscar_proyecto(proyecto_id)
    return AsignacionDAO.empleados_de(proyecto_id)


def renombrar_proyecto(usuario, proyecto_id, nuevo_nombre):
    """Menú heredado 'Actualizar proyecto' con la nueva restricción de cierre."""
    exigir_admin(usuario)
    proyecto = buscar_proyecto(proyecto_id)
    proyecto.verificar_activo()
    proyecto.nombre = nuevo_nombre
    if ProyectoDAO.actualizar(proyecto) != 1:
        raise ReglaNegocioError("El proyecto cambió mientras se editaba; no se guardó.")
    return proyecto


def eliminar_proyecto(usuario, proyecto_id):
    """Menú heredado 'Eliminar proyecto': un proyecto cerrado conserva sus datos.

    Si tiene asignaciones u horas, la clave foránea impide borrarlo
    (el error de BD lo informa el menú).
    """
    exigir_admin(usuario)
    proyecto = buscar_proyecto(proyecto_id)
    proyecto.verificar_activo()
    if ProyectoDAO.eliminar(proyecto.id) != 1:
        raise ReglaNegocioError("El proyecto cambió mientras se eliminaba; no se eliminó.")


def nombre_de_usuario(usuario_id):
    """Para mostrar quién cerró un proyecto o revisó un registro."""
    return UsuarioDAO.nombre_por_id(usuario_id) if usuario_id else None
