"""Estados de proyectos y registros de horas.

Se guardan como texto en la BD, con restricciones CHECK en ambos motores.
"""


class EstadoProyecto:
    """ACTIVO acepta cambios; CERRADO solo permite consultas."""
    # Constantes para no escribir los textos a mano en cada archivo
    ACTIVO = "ACTIVO"
    CERRADO = "CERRADO"
    TODOS = (ACTIVO, CERRADO)


class EstadoRegistro:
    """Estados de un registro de horas durante su revisión."""
    PENDIENTE = "PENDIENTE"
    APROBADO = "APROBADO"
    RECHAZADO = "RECHAZADO"
    TODOS = (PENDIENTE, APROBADO, RECHAZADO)
