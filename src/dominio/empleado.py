from dominio.departamento import Departamento


class Empleado:
    MIN_NOMBRE = 2
    MAX_NOMBRE = 80
    MIN_CORREO = 5
    MAX_CORREO = 150

    def __init__(self, nombre: str, correo: str, id=None):
        self.id = id
        self.nombre = nombre
        self.correo = correo
        self.departamento = None

    @staticmethod
    def validar_nombre(nombre):
        if not isinstance(nombre, str):
            raise ValueError("El nombre debe ser texto.")
        nombre = nombre.strip()
        if not (Empleado.MIN_NOMBRE <= len(nombre) <= Empleado.MAX_NOMBRE):
            raise ValueError("El nombre debe tener entre 2 y 80 caracteres.")
        return nombre

    @staticmethod
    def validar_correo(correo):
        if not isinstance(correo, str):
            raise ValueError("El correo debe ser texto.")
        correo = correo.strip()
        if not (Empleado.MIN_CORREO <= len(correo) <= Empleado.MAX_CORREO):
            raise ValueError("El correo debe tener entre 5 y 150 caracteres.")
        if " " in correo:
            raise ValueError("El correo no debe contener espacios internos.")
        if correo.count("@") != 1:
            raise ValueError("El correo debe tener exactamente un @.")
        usuario, dominio = correo.split("@")
        if not usuario:
            raise ValueError("El correo debe incluir un usuario antes del @.")
        if "." not in dominio:
            raise ValueError("El dominio del correo debe incluir un punto.")
        if any(not parte for parte in dominio.split(".")):
            raise ValueError("El dominio del correo no puede tener partes vacías.")
        return correo

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        self._nombre = self.validar_nombre(valor)

    @property
    def correo(self):
        return self._correo

    @correo.setter
    def correo(self, valor):
        self._correo = self.validar_correo(valor)

    @property
    def departamento(self):
        return self._departamento

    @departamento.setter
    def departamento(self, valor):
        if valor is not None and not isinstance(valor, Departamento):
            raise ValueError("Asigna un Departamento o None.")
        self._departamento = valor

    def mostrar_datos(self) -> str:
        return f""" nombre: {self.nombre}
                    correo: {self.correo}
                    id: {self.id}"""
        