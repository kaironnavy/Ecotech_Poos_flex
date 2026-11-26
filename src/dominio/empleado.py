from datetime import date
from dominio.departamento import Departamento


class Empleado:
    MIN_NOMBRE = 2
    MAX_NOMBRE = 80
    MIN_CORREO = 5
    MAX_CORREO = 150
    MIN_DIRECCION = 5
    MAX_DIRECCION = 150

    def __init__(self, nombre: str, correo: str, direccion: str, salario: float, fecha_contrato: str, id=None):
        self.id = id
        self.nombre = nombre
        self.correo = correo
        self.direccion = direccion
        self.salario = salario
        self.fecha_contrato = fecha_contrato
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

    @staticmethod
    def validar_direccion(direccion):
        if not isinstance(direccion, str):
            raise ValueError("La dirección debe ser texto.")
        direccion = direccion.strip()
        if not (Empleado.MIN_DIRECCION <= len(direccion) <= Empleado.MAX_DIRECCION):
            raise ValueError("La dirección debe tener entre 5 y 150 caracteres.")
        return direccion

    @staticmethod
    def validar_salario(salario):
        if isinstance(salario, bool) or not isinstance(salario, (int, float)):
            raise ValueError("El salario debe ser numérico.")
        if salario <= 0:
            raise ValueError("El salario debe ser mayor que 0.")
        return float(salario)

    @staticmethod
    def validar_fecha_contrato(fecha_contrato):
        if isinstance(fecha_contrato, date):
            return fecha_contrato.isoformat()
        if not isinstance(fecha_contrato, str):
            raise ValueError("La fecha de contrato debe ser texto en formato AAAA-MM-DD.")
        fecha_limpia = fecha_contrato.strip()
        try:
            date.fromisoformat(fecha_limpia)
        except ValueError:
            raise ValueError("La fecha de contrato debe tener formato AAAA-MM-DD (ej. 2026-10-20).")
        return fecha_limpia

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
    def direccion(self):
        return self._direccion

    @direccion.setter
    def direccion(self, valor):
        self._direccion = self.validar_direccion(valor)

    @property
    def salario(self):
        return self._salario

    @salario.setter
    def salario(self, valor):
        self._salario = self.validar_salario(valor)

    @property
    def fecha_contrato(self):
        return self._fecha_contrato

    @fecha_contrato.setter
    def fecha_contrato(self, valor):
        self._fecha_contrato = self.validar_fecha_contrato(valor)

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
                    direccion: {self.direccion}
                    salario: {self.salario}
                    fecha_contrato: {self.fecha_contrato}
                    id: {self.id}"""