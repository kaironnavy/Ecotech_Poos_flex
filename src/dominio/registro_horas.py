"""Clase RegistroHoras: horas trabajadas y su revisión."""
from datetime import date

from dominio.errores import ReglaNegocioError
from dominio.estados import EstadoRegistro


class RegistroHoras:
    """Horas que un empleado trabajó en un proyecto donde está asignado.

    Al crearse queda PENDIENTE. El administrador lo aprueba (APROBADO, ya no
    cambia) o lo rechaza con un motivo (RECHAZADO). Un registro rechazado se
    corrige y vuelve a PENDIENTE para revisarse otra vez.

    Fecha, horas, descripción y estado no tienen setter: solo cambian con
    aprobar(), rechazar() y corregir_y_reenviar(), que validan antes.
    ultima_decision, motivo_rechazo, revisado_por y fecha_decision guardan la
    última revisión aunque el registro vuelva a PENDIENTE.
    """

    # Límites de las validaciones (el de horas también está como CHECK en la BD)
    MAX_HORAS = 24
    MAX_DESCRIPCION = 255
    MIN_MOTIVO = 5
    MAX_MOTIVO = 255

    def __init__(self, empleado_id, proyecto_id, fecha, horas, descripcion="", id=None,
                 estado=EstadoRegistro.PENDIENTE, ultima_decision=None, motivo_rechazo=None,
                 revisado_por=None, fecha_decision=None):
        self.id = id
        # Cada dato pasa por su validación; si alguno falla se lanza ValueError
        self.empleado_id = self.validar_id(empleado_id, "empleado")
        self.proyecto_id = self.validar_id(proyecto_id, "proyecto")
        self._fecha = self.validar_fecha(fecha)
        self._horas = self.validar_horas(horas)
        self._descripcion = self.validar_descripcion(descripcion)
        # Un registro nuevo parte PENDIENTE; los demás estados vienen de la BD
        if estado not in EstadoRegistro.TODOS:
            raise ValueError("Estado de registro no válido.")
        self._estado = estado
        self._ultima_decision = ultima_decision
        self._motivo_rechazo = motivo_rechazo
        self._revisado_por = revisado_por
        self._fecha_decision = fecha_decision

    # ---------------------------------------------------------- validaciones
    @staticmethod
    def validar_id(valor, nombre):
        """El ID tiene que ser un entero mayor que 0."""
        if type(valor) is not int or valor <= 0:
            raise ValueError(f"El ID del {nombre} debe ser un entero positivo.")
        return valor

    @staticmethod
    def validar_fecha(fecha):
        """Acepta un date o un texto AAAA-MM-DD. No se aceptan fechas futuras."""
        if isinstance(fecha, date):
            fecha_obj = fecha
        elif isinstance(fecha, str):
            try:
                fecha_obj = date.fromisoformat(fecha.strip())
            except ValueError:
                raise ValueError("La fecha debe tener formato AAAA-MM-DD (ej. 2026-12-04).")
        else:
            raise ValueError("La fecha debe ser texto en formato AAAA-MM-DD.")
        if fecha_obj > date.today():
            raise ValueError("La fecha no puede ser futura.")
        return fecha_obj.isoformat()

    @staticmethod
    def validar_horas(horas):
        """Más de 0 y máximo 24 horas. Se redondea a 2 decimales."""
        if isinstance(horas, bool) or not isinstance(horas, (int, float)):
            raise ValueError("Las horas deben ser numéricas.")
        if not 0 < horas <= RegistroHoras.MAX_HORAS:
            raise ValueError("Las horas deben ser mayores que 0 y como máximo 24.")
        return round(float(horas), 2)

    @staticmethod
    def validar_descripcion(descripcion):
        """La descripción es opcional; si viene, máximo 255 caracteres."""
        if descripcion is None:
            return ""
        if not isinstance(descripcion, str):
            raise ValueError("La descripción debe ser texto.")
        descripcion = descripcion.strip()
        if len(descripcion) > RegistroHoras.MAX_DESCRIPCION:
            raise ValueError("La descripción admite como máximo 255 caracteres.")
        return descripcion

    @staticmethod
    def validar_motivo(motivo):
        """El motivo del rechazo es obligatorio: entre 5 y 255 caracteres."""
        if not isinstance(motivo, str):
            raise ValueError("El motivo debe ser texto.")
        motivo = motivo.strip()
        if not RegistroHoras.MIN_MOTIVO <= len(motivo) <= RegistroHoras.MAX_MOTIVO:
            raise ValueError("El motivo del rechazo debe tener entre 5 y 255 caracteres.")
        return motivo

    # ----------------------------------------------------- propiedades (lectura)
    @property
    def fecha(self):
        return self._fecha

    @property
    def horas(self):
        return self._horas

    @property
    def descripcion(self):
        return self._descripcion

    @property
    def estado(self):
        return self._estado

    @property
    def ultima_decision(self):
        return self._ultima_decision

    @property
    def motivo_rechazo(self):
        return self._motivo_rechazo

    @property
    def revisado_por(self):
        return self._revisado_por

    @property
    def fecha_decision(self):
        return self._fecha_decision

    # ------------------------------------------------- transiciones de estado
    def _exigir_estado(self, esperado, accion):
        """Lanza ReglaNegocioError si el registro no está en el estado esperado."""
        if self._estado != esperado:
            raise ReglaNegocioError(
                f"No se puede {accion}: el registro está {self._estado} (debe estar {esperado})."
            )

    def aprobar(self, usuario_id, ahora):
        """Solo se aprueba un registro PENDIENTE. Guarda quién lo aprobó y cuándo."""
        self._exigir_estado(EstadoRegistro.PENDIENTE, "aprobar")
        self._estado = EstadoRegistro.APROBADO
        self._ultima_decision = EstadoRegistro.APROBADO
        self._motivo_rechazo = None
        self._revisado_por = usuario_id
        self._fecha_decision = ahora

    def rechazar(self, usuario_id, motivo, ahora):
        """Solo se rechaza un registro PENDIENTE y con un motivo válido."""
        self._exigir_estado(EstadoRegistro.PENDIENTE, "rechazar")
        # Si el motivo no es válido el registro no cambia
        motivo = self.validar_motivo(motivo)
        self._estado = EstadoRegistro.RECHAZADO
        self._ultima_decision = EstadoRegistro.RECHAZADO
        self._motivo_rechazo = motivo
        self._revisado_por = usuario_id
        self._fecha_decision = ahora

    def corregir_y_reenviar(self, fecha, horas, descripcion):
        """Solo un registro RECHAZADO se corrige; al reenviarlo vuelve a PENDIENTE."""
        if self._estado == EstadoRegistro.APROBADO:
            raise ReglaNegocioError("Un registro aprobado no se puede modificar.")
        self._exigir_estado(EstadoRegistro.RECHAZADO, "corregir")
        self._fecha = self.validar_fecha(fecha)
        self._horas = self.validar_horas(horas)
        self._descripcion = self.validar_descripcion(descripcion)
        # Vuelve a PENDIENTE; la última decisión y su motivo se conservan
        self._estado = EstadoRegistro.PENDIENTE

    def verificar_eliminable(self):
        """Un registro aprobado no se puede eliminar."""
        if self._estado == EstadoRegistro.APROBADO:
            raise ReglaNegocioError("Un registro aprobado no se puede eliminar.")

    def mostrar_datos(self) -> str:
        """Una línea con el registro y, si ya se revisó, la última decisión."""
        texto = (f"#{self.id} | Proyecto {self.proyecto_id} | {self.fecha} | "
                 f"{self.horas:g} h | {self.estado} | {self.descripcion}")
        if self._ultima_decision:
            texto += f"\n     Última decisión: {self._ultima_decision} el {self._fecha_decision}"
            if self._motivo_rechazo:
                texto += f" | Motivo: {self._motivo_rechazo}"
        return texto
