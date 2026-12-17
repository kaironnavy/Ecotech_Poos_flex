"""Resumen de horas aprobadas de un proyecto."""


class ResumenHorasProyecto:
    """Horas APROBADAS por empleado y total de un proyecto.

    Tiene el mismo método generar() que los reportes de reporte.py, por eso
    se puede imprimir en el mismo ciclo que ellos (polimorfismo).
    """

    def __init__(self, proyecto, horas_por_empleado):
        self.proyecto = proyecto
        # Cada fila es (nombre del empleado, horas aprobadas)
        self._filas = [(nombre, round(float(horas), 2)) for nombre, horas in horas_por_empleado]

    @property
    def filas(self) -> tuple:
        return tuple(self._filas)

    @property
    def total(self) -> float:
        # Sin horas aprobadas la suma de una lista vacía es 0
        return round(sum(horas for _, horas in self._filas), 2)

    def generar(self) -> str:
        """Tabla de horas por empleado con el total al final."""
        lineas = [f"\n--- Horas aprobadas: {self.proyecto.nombre} [{self.proyecto.estado}] ---"]
        if not self._filas:
            lineas.append("Sin horas aprobadas.")
        for nombre, horas in self._filas:
            lineas.append(f"{nombre:<25} {horas:>8.2f} h")
        lineas.append(f"{'TOTAL':<25} {self.total:>8.2f} h")
        return "\n".join(lineas)
