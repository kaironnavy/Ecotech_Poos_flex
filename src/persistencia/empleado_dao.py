from dominio.empleado import Empleado
from persistencia.conexion import abrir_conexion, obtener_motor


class EmpleadoDAO:
    @staticmethod
    def insertar(empleado):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"""
        INSERT INTO empleado (nombre, correo, direccion, salario, fecha_contrato)
        VALUES ({marcador}, {marcador}, {marcador}, {marcador}, {marcador})
        """
        cursor.execute(
            sql,
            (
                empleado.nombre,
                empleado.correo,
                empleado.direccion,
                empleado.salario,
                empleado.fecha_contrato,
            ),
        )
        empleado.id = cursor.lastrowid
        conexion.commit()
        conexion.close()
        return empleado

    @staticmethod
    def listar():
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        sql = (
            "SELECT id, nombre, correo, direccion, salario, fecha_contrato "
            "FROM empleado ORDER BY id"
        )
        cursor.execute(sql)
        filas = cursor.fetchall()
        empleados = []
        for id_empleado, nombre, correo, direccion, salario, fecha_contrato in filas:
            empleado = Empleado(
                nombre=nombre,
                correo=correo,
                direccion=direccion,
                salario=float(salario),
                fecha_contrato=str(fecha_contrato),
                id=id_empleado,
            )
            empleados.append(empleado)
        conexion.close()
        return empleados

    @staticmethod
    def buscar_por_id(id_empleado):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = (
            "SELECT id, nombre, correo, direccion, salario, fecha_contrato "
            f"FROM empleado WHERE id = {marcador}"
        )
        cursor.execute(sql, (id_empleado,))
        fila = cursor.fetchone()
        conexion.close()
        if fila is None:
            return None
        id_emp, nombre, correo, direccion, salario, fecha_contrato = fila
        return Empleado(
            nombre=nombre,
            correo=correo,
            direccion=direccion,
            salario=float(salario),
            fecha_contrato=str(fecha_contrato),
            id=id_emp,
        )

    @staticmethod
    def actualizar(empleado):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = (
            f"UPDATE empleado SET nombre = {marcador}, correo = {marcador}, "
            f"direccion = {marcador}, salario = {marcador}, fecha_contrato = {marcador} "
            f"WHERE id = {marcador}"
        )
        cursor.execute(
            sql,
            (
                empleado.nombre,
                empleado.correo,
                empleado.direccion,
                empleado.salario,
                empleado.fecha_contrato,
                empleado.id,
            ),
        )
        filas = cursor.rowcount
        conexion.commit()
        conexion.close()
        return filas

    @staticmethod
    def actualizar_departamento(empleado):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        id_dep = empleado.departamento.id if empleado.departamento else None
        sql = f"UPDATE empleado SET departamento_id = {marcador} WHERE id = {marcador}"
        cursor.execute(sql, (id_dep, empleado.id))
        filas = cursor.rowcount
        conexion.commit()
        conexion.close()
        return filas

    @staticmethod
    def eliminar(id_empleado):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"DELETE FROM empleado WHERE id = {marcador}"
        cursor.execute(sql, (id_empleado,))
        filas = cursor.rowcount
        conexion.commit()
        conexion.close()
        return filas