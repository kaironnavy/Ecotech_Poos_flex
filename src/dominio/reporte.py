"""Reportes de empleados (herencia y polimorfismo)."""


class ReporteEmpleados:
    """Reporte general con todos los empleados."""
    def __init__(self, empleados):
        self.empleados = list(empleados)

    def _formatear(self, empleados, titulo):
        """Arma el texto del reporte. Lo usan las dos clases."""
        lineas = [f"\n--- {titulo} ---"]
        if not empleados:
            lineas.append("No hay empleados registrados.")
        else:
            for emp in empleados:
                lineas.append(f"{emp.id}: {emp.nombre} - {emp.correo}")
        return "\n".join(lineas)

    def generar(self):
        """Reporte con todos los empleados."""
        return self._formatear(self.empleados, "Reporte general")


class ReportePorDepartamento(ReporteEmpleados):
    """Hereda de ReporteEmpleados, pero solo con los empleados de un departamento."""
    def __init__(self, departamento):
        # Reutiliza el constructor de la clase padre
        super().__init__(departamento.empleados)
        self.departamento = departamento

    def generar(self):
        """Sobrescribe generar() para usar el nombre del departamento como título."""
        titulo = f"Departamento: {self.departamento.nombre}"
        return self._formatear(self.empleados, titulo)


def imprimir_reportes(empleados, departamento):
    """Llama a generar() en reportes de distinto tipo (polimorfismo)."""
    reportes = [
        ReporteEmpleados(empleados),
        ReportePorDepartamento(departamento),
    ]
    for reporte in reportes:
        print(reporte.generar())