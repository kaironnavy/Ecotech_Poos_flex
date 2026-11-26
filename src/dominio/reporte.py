class ReporteEmpleados:
    def __init__(self, empleados):
        self.empleados = list(empleados)

    def _formatear(self, empleados, titulo):
        lineas = [f"\n--- {titulo} ---"]
        if not empleados:
            lineas.append("No hay empleados registrados.")
        else:
            for emp in empleados:
                lineas.append(f"{emp.id}: {emp.nombre} - {emp.correo}")
        return "\n".join(lineas)

    def generar(self):
        return self._formatear(self.empleados, "Reporte general")


class ReportePorDepartamento(ReporteEmpleados):
    def __init__(self, departamento):
        super().__init__(departamento.empleados)
        self.departamento = departamento

    def generar(self):
        titulo = f"Departamento: {self.departamento.nombre}"
        return self._formatear(self.empleados, titulo)


def imprimir_reportes(empleados, departamento):
    reportes = [
        ReporteEmpleados(empleados),
        ReportePorDepartamento(departamento),
    ]
    for reporte in reportes:
        print(reporte.generar())