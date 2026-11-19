from dominio.departamento import Departamento
from dominio.empleado import Empleado
from persistencia.conexion import abrir_conexion, obtener_motor


class DepartamentoDAO:
    @staticmethod
    def insertar(departamento):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"""
        INSERT INTO departamento (nombre)
        VALUES ({marcador})
        """
        cursor.execute(sql, (departamento.nombre,))
        departamento.id = cursor.lastrowid
        conexion.commit()
        conexion.close()
        return departamento

    @staticmethod
    def listar():
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        sql = (
            "SELECT id, nombre "
            "FROM departamento ORDER BY id"
        )
        cursor.execute(sql)
        filas = cursor.fetchall()
        departamentos = []
        for id_dep, nombre in filas:
            departamento = Departamento(nombre=nombre, id=id_dep)
            departamentos.append(departamento)
        conexion.close()
        return departamentos

    @staticmethod
    def buscar_por_id(id_dep):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = (
            "SELECT id, nombre "
            f"FROM departamento WHERE id = {marcador}"
        )
        cursor.execute(sql, (id_dep,))
        fila = cursor.fetchone()
        conexion.close()
        if fila is None:
            return None
        id_departamento, nombre = fila
        return Departamento(nombre=nombre, id=id_departamento)

    @staticmethod
    def buscar_con_empleados(id_dep):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"""
        SELECT d.id, d.nombre, e.id, e.nombre, e.correo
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
        for _, _, id_emp, nombre, correo in filas:
            if id_emp is not None:
                empleado = Empleado(nombre, correo, id=id_emp)
                departamento.agregar_empleado(empleado)
        return departamento

    @staticmethod
    def actualizar(departamento):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"UPDATE departamento SET nombre = {marcador} WHERE id = {marcador}"
        cursor.execute(sql, (departamento.nombre, departamento.id))
        filas = cursor.rowcount
        conexion.commit()
        conexion.close()
        return filas

    @staticmethod
    def eliminar(id_dep):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"DELETE FROM departamento WHERE id = {marcador}"
        cursor.execute(sql, (id_dep,))
        filas = cursor.rowcount
        conexion.commit()
        conexion.close()
        return filas