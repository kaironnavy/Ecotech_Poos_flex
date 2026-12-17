"""Control de permisos. Los servicios llaman a estas funciones al comienzo de cada operación."""


def exigir_sesion(sesion):
    """La sesión debe ser un diccionario con un rol válido y un empleado_id positivo."""
    if not isinstance(sesion, dict):
        raise PermissionError("Inicie sesión.")
    if sesion.get("rol") not in ("admin", "empleado"):
        raise PermissionError("Acceso no permitido.")
    empleado_id = sesion.get("empleado_id")
    if type(empleado_id) is not int or empleado_id <= 0:
        raise PermissionError("Sesión inválida.")


def exigir_admin(sesion):
    """Solo deja pasar al rol admin."""
    exigir_sesion(sesion)
    if sesion["rol"] != "admin":
        raise PermissionError("Acción solo para administrador.")


def exigir_empleado(sesion):
    """Solo una cuenta con rol empleado registra y corrige horas."""
    exigir_sesion(sesion)
    if sesion["rol"] != "empleado":
        raise PermissionError("Acción solo para empleados.")


def exigir_propietario(sesion, empleado_id):
    """El empleado solo accede a sus propios registros."""
    exigir_sesion(sesion)
    if sesion["empleado_id"] != empleado_id:
        raise PermissionError("No puede acceder a registros de otra persona.")
