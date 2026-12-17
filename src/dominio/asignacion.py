"""Clase Asignacion: une a un empleado con un proyecto."""


class Asignacion:
    """Relación muchos a muchos entre Empleado y Proyecto.

    Solo un empleado asignado puede registrar horas en el proyecto.
    """

    def __init__(self, empleado_id: int, proyecto_id: int):
        self.empleado_id = self.validar_id(empleado_id, "empleado")
        self.proyecto_id = self.validar_id(proyecto_id, "proyecto")

    @staticmethod
    def validar_id(valor, nombre):
        """El ID tiene que ser un entero mayor que 0 (con type() se descartan True y False)."""
        if type(valor) is not int or valor <= 0:
            raise ValueError(f"El ID del {nombre} debe ser un entero positivo.")
        return valor
