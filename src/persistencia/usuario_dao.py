"""Acceso a la tabla usuario."""
from dominio.usuario import Usuario
from persistencia.conexion import abrir_conexion, obtener_motor, transaccion


class UsuarioDAO:
    """Consultas SQL de las cuentas de usuario."""
    @staticmethod
    def insertar(usuario):
        """Guarda la cuenta con el hash de la contraseña."""
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"""
        INSERT INTO usuario (empleado_id, nombre_usuario, password_hash, rol)
        VALUES ({marcador}, {marcador}, {marcador}, {marcador})
        """
        # Rollback y cierre de la conexión aunque la sentencia falle
        with transaccion() as cursor:
            cursor.execute(
                sql,
                (usuario.empleado_id, usuario.nombre_usuario, usuario.password_hash, usuario.rol),
            )
            usuario.id = cursor.lastrowid
            return usuario

    @staticmethod
    def buscar_por_nombre(nombre_usuario):
        """La cuenta con ese nombre de usuario, o None. Se usa en el login."""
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

    @staticmethod
    def nombre_por_id(id_usuario):
        """Nombre de la cuenta que cerró un proyecto o revisó un registro."""
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"SELECT nombre_usuario FROM usuario WHERE id = {marcador}"
        cursor.execute(sql, (id_usuario,))
        fila = cursor.fetchone()
        conexion.close()
        return fila[0] if fila else None
