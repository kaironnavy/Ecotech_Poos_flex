from dominio.usuario import Usuario
from persistencia.conexion import abrir_conexion, obtener_motor


class UsuarioDAO:
    @staticmethod
    def insertar(usuario):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"""
        INSERT INTO usuario (empleado_id, nombre_usuario, password_hash, rol)
        VALUES ({marcador}, {marcador}, {marcador}, {marcador})
        """
        cursor.execute(
            sql,
            (usuario.empleado_id, usuario.nombre_usuario, usuario.password_hash, usuario.rol),
        )
        usuario.id = cursor.lastrowid
        conexion.commit()
        conexion.close()
        return usuario

    @staticmethod
    def buscar_por_nombre(nombre_usuario):
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"""
        SELECT id, empleado_id, nombre_usuario, password_hash, rol
        FROM usuario
        WHERE nombre_usuario = {marcador}
        """
        cursor.execute(sql, (nombre_usuario,))
        fila = cursor.fetchone()
        conexion.close()
        if fila is None:
            return None
        id_u, id_e, nombre, hash_pw, rol = fila
        return Usuario(nombre, hash_pw, id_e, id=id_u, rol=rol)