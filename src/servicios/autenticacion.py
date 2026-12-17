"""Registro de cuentas e inicio de sesión con bcrypt."""
import bcrypt
from dominio.usuario import Usuario
from persistencia.usuario_dao import UsuarioDAO

# bcrypt solo considera los primeros 72 bytes de la contraseña
MAX_BYTES_BCRYPT = 72


def crear_hash(clave):
    """Valida la contraseña y devuelve su hash bcrypt (gensalt agrega una sal aleatoria)."""
    clave = Usuario.validar_clave(clave)
    clave_bytes = clave.encode("utf-8")
    if len(clave_bytes) > MAX_BYTES_BCRYPT:
        raise ValueError("Máximo 72 bytes UTF-8 para bcrypt.")
    return bcrypt.hashpw(clave_bytes, bcrypt.gensalt()).decode("utf-8")


def registrar_usuario(nombre_usuario, clave, empleado_id, rol="empleado"):
    """Crea la cuenta guardando solo el hash de la contraseña."""
    password_hash = crear_hash(clave)
    usuario = Usuario(
        nombre_usuario=nombre_usuario,
        password_hash=password_hash,
        empleado_id=empleado_id,
        rol=rol,
    )
    return UsuarioDAO.insertar(usuario)


def autenticar(nombre, clave):
    """Revisa usuario y contraseña. Si están bien devuelve la sesión; si no, None."""
    nombre = Usuario.normalizar_usuario(nombre)
    if not isinstance(clave, str):
        return None
    datos = clave.encode("utf-8")
    if not 0 < len(datos) <= MAX_BYTES_BCRYPT:
        return None
    cuenta = UsuarioDAO.buscar_por_nombre(nombre)
    if cuenta is None:
        return None
    # checkpw compara la clave ingresada con el hash guardado
    if not bcrypt.checkpw(datos, cuenta.password_hash.encode("utf-8")):
        return None
    # La sesión no incluye la contraseña ni el hash
    return {
        "id": cuenta.id,
        "empleado_id": cuenta.empleado_id,
        "nombre_usuario": cuenta.nombre_usuario,
        "rol": cuenta.rol,
    }