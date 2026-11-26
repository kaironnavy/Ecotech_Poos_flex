@staticmethod
    def buscar_con_empleados(id_dep):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"""
        SELECT d.id, d.nombre, e.id, e.nombre, e.correo, e.direccion, e.salario, e.fecha_contrato
        FROM departamento d
        LEFT JOIN empleado e ON e.departamento_id = d.id
        WHERE d.id = {marcador}
        ORDER BY e.id
        """
        cursor.execute(sql, (id_dep,))
        filas = cursor.fetchall()
        conexion.close()
        if not filas:
            return None
        departamento = Departamento(filas[0][1], id=filas[0][0])
        for _, _, id_emp, nombre, correo, direccion, salario, fecha_contrato in filas:
            if id_emp is not None:
                empleado = Empleado(
                    nombre=nombre,
                    correo=correo,
                    direccion=direccion,
                    salario=float(salario),
                    fecha_contrato=str(fecha_contrato),
                    id=id_emp,
                )
                departamento.agregar_empleado(empleado)
        return departamento