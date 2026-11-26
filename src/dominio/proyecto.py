class Proyecto:
    MIN_NOMBRE = 2
    MAX_NOMBRE = 80

    def __init__(self, nombre: str, id=None):
        self.id = id
        self.nombre = nombre

    @staticmethod
    def validar_nombre(nombre):
        if not isinstance(nombre, str):
            raise ValueError("El nombre debe ser texto.")
        nombre = nombre.strip()
        if not (Proyecto.MIN_NOMBRE <= len(nombre) <= Proyecto.MAX_NOMBRE):
            raise ValueError("El nombre debe tener entre 2 y 80 caracteres.")
        return nombre

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        self._nombre = self.validar_nombre(valor)

    def mostrar_datos(self) -> str:
        return f""" nombre: {self.nombre}
                    id: {self.id}"""