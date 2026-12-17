"""Excepciones propias de EcoTech."""


class ReglaNegocioError(Exception):
    """Error para acciones que no cumplen una regla del negocio.

    Por ejemplo: modificar un registro aprobado o cerrar un proyecto con
    pendientes. Los datos inválidos usan ValueError y la falta de permisos
    usa PermissionError.
    """
