"""Departamentos de la empresa."""


class Departamento:
    """Departamento con la lista de sus empleados."""
    # Largo permitido para el nombre
    MIN_NOMBRE = 2
    MAX_NOMBRE = 80

    def __init__(self, nombre: str, id=None):
        self.id = id
        self.nombre = nombre
        # Lista privada: desde afuera se lee con la propiedad empleados
        self._empleados: list = []

    @staticmethod
    def validar_nombre(nombre):
        """Quita los espacios de los extremos y revisa el largo. Si no cumple lanza ValueError."""
        if not isinstance(nombre, str):
            raise ValueError("El nombre debe ser texto.")
        nombre = nombre.strip()
        if not (Departamento.MIN_NOMBRE <= len(nombre) <= Departamento.MAX_NOMBRE):
            raise ValueError("El nombre debe tener entre 2 y 80 caracteres.")
        return nombre

    # Al asignar el nombre se llama a la validación (encapsulamiento)
    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        self._nombre = self.validar_nombre(valor)

    # Devuelve una tupla para que la lista no se pueda modificar desde afuera
    @property
    def empleados(self) -> tuple:
        return tuple(self._empleados)

    def cantidad_empleados(self) -> int:
        return len(self._empleados)

    def agregar_empleado(self, empleado) -> bool:
        """Asocia el empleado a este departamento. Retorna False si ya estaba."""
        empleado.departamento = self
        if empleado not in self._empleados:
            self._empleados.append(empleado)
            return True
        return False