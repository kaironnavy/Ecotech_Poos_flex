from dominio.proyecto import Proyecto
from persistencia.conexion import abrir_conexion, obtener_motor


class ProyectoDAO:
    @staticmethod
    def insertar(proyecto):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"""
        INSERT INTO proyecto (nombre)
        VALUES ({marcador})
        """
        cursor.execute(sql, (proyecto.nombre,))
        proyecto.id = cursor.lastrowid
        conexion.commit()
        conexion.close()
        return proyecto

    @staticmethod
    def listar():
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        sql = (
            "SELECT id, nombre "
            "FROM proyecto ORDER BY id"
        )
        cursor.execute(sql)
        filas = cursor.fetchall()
        proyectos = []
        for id_proyecto, nombre in filas:
            proyecto = Proyecto(nombre=nombre, id=id_proyecto)
            proyectos.append(proyecto)
        conexion.close()
        return proyectos

    @staticmethod
    def buscar_por_id(id_proyecto):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = (
            "SELECT id, nombre "
            f"FROM proyecto WHERE id = {marcador}"
        )
        cursor.execute(sql, (id_proyecto,))
        fila = cursor.fetchone()
        conexion.close()
        if fila is None:
            return None
        id_proy, nombre = fila
        return Proyecto(nombre=nombre, id=id_proy)

    @staticmethod
    def actualizar(proyecto):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"UPDATE proyecto SET nombre = {marcador} WHERE id = {marcador}"
        cursor.execute(sql, (proyecto.nombre, proyecto.id))
        filas = cursor.rowcount
        conexion.commit()
        conexion.close()
        return filas

    @staticmethod
    def eliminar(id_proyecto):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"DELETE FROM proyecto WHERE id = {marcador}"
        cursor.execute(sql, (id_proyecto,))
        filas = cursor.rowcount
        conexion.commit()
        conexion.close()
        return filas