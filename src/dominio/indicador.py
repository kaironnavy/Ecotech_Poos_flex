"""Clase Indicador: un indicador económico (como la UF) en una fecha."""
from datetime import date


class Indicador:
    """Indicador obtenido desde la API o leído desde la BD."""
    def __init__(self, codigo: str, fecha: str, valor: float):
        self.codigo = self.validar_codigo(codigo)
        self.fecha = self.validar_fecha(fecha)
        self.valor = self.validar_valor(valor)

    @staticmethod
    def validar_codigo(codigo):
        """Código obligatorio, en minúsculas y de máximo 10 caracteres."""
        if not isinstance(codigo, str) or not codigo.strip():
            raise ValueError("El código del indicador es obligatorio.")
        codigo_limpio = codigo.strip().lower()
        if len(codigo_limpio) > 10:
            raise ValueError("El código no puede superar 10 caracteres.")
        return codigo_limpio

    @staticmethod
    def validar_fecha(fecha):
        """Se queda con los primeros 10 caracteres (AAAA-MM-DD) de la fecha."""
        if not isinstance(fecha, str) or len(fecha.strip()) < 10:
            raise ValueError("La fecha del indicador debe tener formato AAAA-MM-DD.")
        fecha_corta = fecha.strip()[:10]
        try:
            date.fromisoformat(fecha_corta)
        except ValueError:
            raise ValueError("Fecha de indicador inválida.")
        return fecha_corta

    @staticmethod
    def validar_valor(valor):
        """El valor tiene que ser un número mayor que 0."""
        if isinstance(valor, bool) or not isinstance(valor, (int, float)):
            raise ValueError("El valor del indicador debe ser numérico.")
        if valor <= 0:
            raise ValueError("El valor del indicador debe ser mayor que 0.")
        return float(valor)