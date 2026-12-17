"""Clase Proyecto y la regla de cierre."""
from dominio.errores import ReglaNegocioError
from dominio.estados import EstadoProyecto


class Proyecto:
    """Proyecto de EcoTech. Puede estar ACTIVO o CERRADO."""
    MIN_NOMBRE = 2
    MAX_NOMBRE = 80

    def __init__(self, nombre: str, id=None, estado=EstadoProyecto.ACTIVO,
                 cerrado_por=None, fecha_cierre=None):
        self.id = id
        self.nombre = nombre
        # El estado no tiene setter público: solo cambia con cerrar()
        self._estado = self.validar_estado(estado)
        # Quién cerró el proyecto y cuándo (None mientras está activo)
        self._cerrado_por = cerrado_por
        self._fecha_cierre = fecha_cierre

    @staticmethod
    def validar_nombre(nombre):
        """Quita los espacios de los extremos y revisa el largo."""
        if not isinstance(nombre, str):
            raise ValueError("El nombre debe ser texto.")
        nombre = nombre.strip()
        if not (Proyecto.MIN_NOMBRE <= len(nombre) <= Proyecto.MAX_NOMBRE):
            raise ValueError("El nombre debe tener entre 2 y 80 caracteres.")
        return nombre

    @staticmethod
    def validar_estado(estado):
        """El estado tiene que ser uno de EstadoProyecto."""
        if estado not in EstadoProyecto.TODOS:
            raise ValueError("Estado de proyecto no válido.")
        return estado

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        self._nombre = self.validar_nombre(valor)

    # estado, cerrado_por y fecha_cierre son de solo lectura (no tienen setter)
    @property
    def estado(self):
        return self._estado

    @property
    def cerrado_por(self):
        return self._cerrado_por

    @property
    def fecha_cierre(self):
        return self._fecha_cierre

    def esta_activo(self) -> bool:
        return self._estado == EstadoProyecto.ACTIVO

    def verificar_activo(self):
        """Lanza ReglaNegocioError si el proyecto está cerrado. Se usa antes de cada cambio."""
        if not self.esta_activo():
            raise ReglaNegocioError(
                f"El proyecto '{self.nombre}' está cerrado: solo se puede consultar."
            )

    def cerrar(self, usuario_id, cantidad_pendientes, ahora):
        """Cierra el proyecto si está activo y no le quedan registros pendientes."""
        self.verificar_activo()
        if cantidad_pendientes > 0:
            raise ReglaNegocioError(
                f"No se puede cerrar: hay {cantidad_pendientes} registro(s) pendiente(s) de revisión."
            )
        # Pasó las dos reglas: cambia el estado y se guarda quién cerró y cuándo
        self._estado = EstadoProyecto.CERRADO
        self._cerrado_por = usuario_id
        self._fecha_cierre = ahora

    def mostrar_datos(self) -> str:
        """Texto con los datos del proyecto; si está cerrado agrega fecha y responsable."""
        texto = f""" nombre: {self.nombre}
                    id: {self.id}
                    estado: {self.estado}"""
        if not self.esta_activo():
            texto += f"\n                    cerrado el {self.fecha_cierre} por el usuario {self.cerrado_por}"
        return texto
