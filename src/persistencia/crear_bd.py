import bcrypt
from persistencia.conexion import abrir_conexion, obtener_motor


def crear_tablas():
    conexion = abrir_conexion()
    cursor = conexion.cursor()
    if obtener_motor() == "sqlite":
        sql_departamento = """
        CREATE TABLE IF NOT EXISTS departamento (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL UNIQUE
        )
        """
        sql_empleado = """
        CREATE TABLE IF NOT EXISTS empleado (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            correo TEXT NOT NULL UNIQUE,
            direccion TEXT NOT NULL,
            salario REAL NOT NULL,
            fecha_contrato TEXT NOT NULL,
            departamento_id INTEGER NULL,
            FOREIGN KEY (departamento_id) REFERENCES departamento(id)
        )
        """
        sql_proyecto = """
        CREATE TABLE IF NOT EXISTS proyecto (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL
        )
        """
        sql_usuario = """
        CREATE TABLE IF NOT EXISTS usuario (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_usuario TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            empleado_id INTEGER NOT NULL UNIQUE,
            rol TEXT NOT NULL DEFAULT 'empleado',
            FOREIGN KEY (empleado_id) REFERENCES empleado(id)
        )
        """
        sql_indicador = """
        CREATE TABLE IF NOT EXISTS indicador (
            codigo VARCHAR(10) NOT NULL,
            fecha CHAR(10) NOT NULL,
            valor DOUBLE NOT NULL,
            PRIMARY KEY (codigo, fecha)
        )
        """
    else:
        sql_departamento = """
        CREATE TABLE IF NOT EXISTS departamento (
            id INT PRIMARY KEY AUTO_INCREMENT,
            nombre VARCHAR(100) NOT NULL UNIQUE
        )
        """
        sql_empleado = """
        CREATE TABLE IF NOT EXISTS empleado (
            id INT PRIMARY KEY AUTO_INCREMENT,
            nombre VARCHAR(100) NOT NULL,
            correo VARCHAR(150) NOT NULL UNIQUE,
            direccion VARCHAR(150) NOT NULL,
            salario DECIMAL(10, 2) NOT NULL,
            fecha_contrato DATE NOT NULL,
            departamento_id INT NULL,
            FOREIGN KEY (departamento_id) REFERENCES departamento(id)
        )
        """
        sql_proyecto = """
        CREATE TABLE IF NOT EXISTS proyecto (
            id INT PRIMARY KEY AUTO_INCREMENT,
            nombre VARCHAR(100) NOT NULL
        )
        """
        sql_usuario = """
        CREATE TABLE IF NOT EXISTS usuario (
            id INT PRIMARY KEY AUTO_INCREMENT,
            nombre_usuario VARCHAR(40) NOT NULL UNIQUE,
            password_hash VARCHAR(255) NOT NULL,
            empleado_id INT NOT NULL UNIQUE,
            rol VARCHAR(20) NOT NULL DEFAULT 'empleado',
            FOREIGN KEY (empleado_id) REFERENCES empleado(id)
        )
        """
        sql_indicador = """
        CREATE TABLE IF NOT EXISTS indicador (
            codigo VARCHAR(10) NOT NULL,
            fecha CHAR(10) NOT NULL,
            valor DOUBLE NOT NULL,
            PRIMARY KEY (codigo, fecha)
        )
        """

    cursor.execute(sql_departamento)
    cursor.execute(sql_empleado)
    cursor.execute(sql_proyecto)
    cursor.execute(sql_usuario)
    cursor.execute(sql_indicador)
    conexion.commit()
    conexion.close()


def cargar_semillas():
    conexion = abrir_conexion()
    cursor = conexion.cursor()
    cursor.execute("SELECT COUNT(*) FROM usuario")
    if cursor.fetchone()[0] > 0:
        conexion.close()
        return

    marcador = "?" if obtener_motor() == "sqlite" else "%s"

    # 1. Departamentos iniciales
    cursor.execute(f"INSERT INTO departamento (nombre) VALUES ({marcador})", ("Soporte",))
    id_soporte = cursor.lastrowid
    cursor.execute(f"INSERT INTO departamento (nombre) VALUES ({marcador})", ("Desarrollo",))
    id_desarrollo = cursor.lastrowid

    # 2. Empleados iniciales
    sql_emp = f"""
    INSERT INTO empleado (nombre, correo, direccion, salario, fecha_contrato, departamento_id)
    VALUES ({marcador}, {marcador}, {marcador}, {marcador}, {marcador}, {marcador})
    """
    cursor.execute(sql_emp, ("Camila Silva", "admin@ecotech.cl", "Av. Balmaceda 1200", 1500000.0, "2026-03-01", id_desarrollo))
    id_admin_emp = cursor.lastrowid

    cursor.execute(sql_emp, ("Ana Torres", "ana@ecotech.cl", "Los Carrera 450", 950000.0, "2026-05-15", id_soporte))
    id_ana_emp = cursor.lastrowid

    # 3. Cuentas de prueba con hash bcrypt (admin: Admin123 | ana.torres: Ana12345)
    hash_admin = bcrypt.hashpw("Admin123".encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    hash_ana = bcrypt.hashpw("Ana12345".encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    sql_usr = f"""
    INSERT INTO usuario (nombre_usuario, password_hash, empleado_id, rol)
    VALUES ({marcador}, {marcador}, {marcador}, {marcador})
    """
    cursor.execute(sql_usr, ("admin", hash_admin, id_admin_emp, "admin"))
    cursor.execute(sql_usr, ("ana.torres", hash_ana, id_ana_emp, "empleado"))

    conexion.commit()
    conexion.close()


if __name__ == "__main__":
    crear_tablas()
    cargar_semillas()
    print("Base de datos y semillas preparadas correctamente.")