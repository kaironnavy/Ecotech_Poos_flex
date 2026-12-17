"""Acceso a la tabla departamento."""
from dominio.departamento import Departamento
from dominio.empleado import Empleado
from persistencia.conexion import abrir_conexion, obtener_motor, transaccion


class DepartamentoDAO:
    """Consultas SQL de departamentos (CRUD)."""
    @staticmethod
    def insertar(departamento):
        """Guarda el departamento y le asigna el ID que generó la BD."""
        # ? en SQLite y %s en MySQL; los valores nunca se pegan al texto SQL
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"INSERT INTO departamento (nombre) VALUES ({marcador})"
        # Rollback y cierre de la conexión aunque la sentencia falle
        with transaccion() as cursor:
            cursor.execute(sql, (departamento.nombre,))
            departamento.id = cursor.lastrowid
            return departamento

    @staticmethod
    def listar():
        """Todos los departamentos ordenados por ID."""
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        sql = "SELECT id, nombre FROM departamento ORDER BY id"
        cursor.execute(sql)
        filas = cursor.fetchall()
        departamentos = []
        for id_dep, nombre in filas:
            departamentos.append(Departamento(nombre=nombre, id=id_dep))
        conexion.close()
        return departamentos

    @staticmethod
    def buscar_por_id(id_dep):
        """El departamento con ese ID, o None si no existe."""
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"SELECT id, nombre FROM departamento WHERE id = {marcador}"
        cursor.execute(sql, (id_dep,))
        fila = cursor.fetchone()
        conexion.close()
        if fila is None:
            return None
        id_departamento, nombre = fila
        return Departamento(nombre=nombre, id=id_departamento)

    @staticmethod
    def actualizar(departamento):
        """Cambia el nombre. Retorna la cantidad de filas actualizadas."""
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"UPDATE departamento SET nombre = {marcador} WHERE id = {marcador}"
        # Rollback y cierre de la conexión aunque la sentencia falle
        with transaccion() as cursor:
            cursor.execute(sql, (departamento.nombre, departamento.id))
            filas = cursor.rowcount
            return filas

    @staticmethod
    def eliminar(id_dep):
        """Borra el departamento. Si tiene empleados, la clave foránea no lo permite."""
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"DELETE FROM departamento WHERE id = {marcador}"
        # Rollback y cierre de la conexión aunque la sentencia falle
        with transaccion() as cursor:
            cursor.execute(sql, (id_dep,))
            filas = cursor.rowcount
            return filas

    @staticmethod
    def buscar_con_empleados(id_dep):
        """El departamento con sus empleados, en una sola consulta con LEFT JOIN."""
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
            # Un departamento sin empleados trae una fila con los datos del empleado en NULL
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
