"""Clase Usuario: cuenta para iniciar sesión."""


class Usuario:
    """Cuenta de un empleado. Guarda el hash de la contraseña, nunca la contraseña."""
    # Reglas para el nombre de usuario, la contraseña y los roles
    MIN_USUARIO = 3
    MAX_USUARIO = 40
    MIN_CLAVE = 6
    ROLES_PERMITIDOS = ("admin", "empleado")

    def __init__(self, nombre_usuario, password_hash, empleado_id, id=None, rol="empleado"):
        if type(empleado_id) is not int or empleado_id <= 0:
            raise ValueError("El ID del empleado debe ser positivo.")
        self.id = id
        self.empleado_id = empleado_id
        self.nombre_usuario = self.normalizar_usuario(nombre_usuario)
        self.password_hash = password_hash
        self.rol = self.validar_rol(rol)

    @classmethod
    def normalizar_usuario(cls, nombre):
        """Deja el usuario en minúsculas y revisa largo y caracteres."""
        if not isinstance(nombre, str):
            raise TypeError("El usuario debe ser texto.")
        nombre = nombre.strip().lower()
        if not cls.MIN_USUARIO <= len(nombre) <= cls.MAX_USUARIO:
            raise ValueError("Usuario fuera del largo permitido.")
        # Solo letras, números, punto y guion bajo: no pasan comillas ni espacios
        if not all(c.isascii() and (c.isalnum() or c in ("_", ".")) for c in nombre):
            raise ValueError("Use letras ASCII, números, punto o guion bajo.")
        return nombre

    @classmethod
    def validar_clave(cls, clave):
        """La contraseña debe tener al menos 6 caracteres."""
        if not isinstance(clave, str):
            raise TypeError("La contraseña debe ser texto.")
        if len(clave) < cls.MIN_CLAVE:
            raise ValueError(f"Use al menos {cls.MIN_CLAVE} caracteres.")
        return clave

    @classmethod
    def validar_rol(cls, rol):
        """El rol tiene que ser admin o empleado."""
        if rol not in cls.ROLES_PERMITIDOS:
            raise ValueError("Rol de usuario no válido.")
        return rol