import sqlite3
import pymysql
from dominio.empleado import Empleado
from dominio.departamento import Departamento
from persistencia.empleado_dao import EmpleadoDAO
from persistencia.departamento_dao import DepartamentoDAO

IntegrityError = (sqlite3.IntegrityError, pymysql.err.IntegrityError)
OperationalError = (sqlite3.OperationalError, pymysql.err.OperationalError)


# --- ENTRADAS VALIDADAS POR CAMPO (CLASE 4) ---

def solicitar_nombre():
    while True:
        valor = input("Nombre: ")
        try:
            return Empleado.validar_nombre(valor)
        except ValueError as error:
            print(f"Nombre inválido: {error}")


def solicitar_correo():
    while True:
        valor = input("Correo: ")
        try:
            return Empleado.validar_correo(valor)
        except ValueError as error:
            print(f"Correo inválido: {error}")


def solicitar_id(mensaje="ID del empleado: "):
    while True:
        texto = input(mensaje).strip()
        try:
            id_valor = int(texto)
            if id_valor <= 0:
                raise ValueError("El ID debe ser positivo.")
        except ValueError:
            print("Ingresa un entero mayor que 0.")
        else:
            return id_valor


# --- CRUD DE EMPLEADO (CLASES 3, 4 Y 5) ---

def crear_empleado():
    nombre = solicitar_nombre()
    correo = solicitar_correo()
    empleado = Empleado(nombre=nombre, correo=correo)
    try:
        EmpleadoDAO.insertar(empleado)
    except IntegrityError:
        print("No se pudo registrar: ese correo ya está registrado.")
    except OperationalError:
        print("No se pudo acceder a la base de datos.")
    else:
        print(f"Empleado registrado. ID: {empleado.id}")


def listar_empleados():
    try:
        empleados = EmpleadoDAO.listar()
    except OperationalError:
        print("No se pudo acceder a la base de datos.")
        return

    if not empleados:
        print("Todavía no hay empleados registrados.")
    else:
        for empleado in empleados:
            print(f"{empleado.id}: {empleado.nombre} - {empleado.correo}")


def buscar_empleado():
    id_empleado = solicitar_id()
    try:
        empleado = EmpleadoDAO.buscar_por_id(id_empleado)
    except OperationalError:
        print("No se pudo acceder a la base de datos.")
        return

    if empleado is None:
        print("No existe un empleado con ese ID.")
    else:
        print(empleado.mostrar_datos())


def actualizar_empleado():
    empleado = EmpleadoDAO.buscar_por_id(solicitar_id())
    if empleado is None:
        print("No existe un empleado con ese ID.")
        return

    nuevo_nombre = solicitar_nombre()
    nuevo_correo = solicitar_correo()
    if nuevo_nombre == empleado.nombre and nuevo_correo == empleado.correo:
        print("Los datos son los mismos; no hay cambios.")
        return

    empleado.nombre = nuevo_nombre
    empleado.correo = nuevo_correo
    try:
        filas = EmpleadoDAO.actualizar(empleado)
    except IntegrityError:
        print("No se pudo actualizar: ese correo ya está registrado.")
    except OperationalError:
        print("No se pudo acceder a la base de datos.")
    else:
        if filas == 1:
            print("Empleado actualizado correctamente.")
        else:
            print("Vuelve a consultar el estado del empleado.")


def eliminar_empleado():
    empleado = EmpleadoDAO.buscar_por_id(solicitar_id())
    if empleado is None:
        print("No existe un empleado con ese ID.")
        return

    print(f"Seleccionado: {empleado.id} - {empleado.nombre} ({empleado.correo})")
    confirmar = input("¿Confirmas eliminar este empleado? (s/n): ").strip().lower()
    if confirmar != "s":
        print("Eliminación cancelada.")
        return

    try:
        filas = EmpleadoDAO.eliminar(empleado.id)
    except OperationalError:
        print("No se pudo acceder a la base de datos.")
    else:
        if filas == 1:
            print("Empleado eliminado correctamente.")


# --- RELACIÓN EMPLEADO - DEPARTAMENTO (CLASE 5) ---

def seleccionar_departamento():
    departamentos = DepartamentoDAO.listar()
    if not departamentos:
        print("No hay departamentos registrados.")
        return None

    for dep in departamentos:
        print(f"{dep.id}: {dep.nombre}")

    id_dep = solicitar_id("ID del departamento: ")
    departamento = DepartamentoDAO.buscar_por_id(id_dep)
    if departamento is None:
        print("No existe ese departamento.")
        return None
    return departamento


def asignar_departamento():
    empleado = EmpleadoDAO.buscar_por_id(solicitar_id())
    if empleado is None:
        print("No existe ese empleado.")
        return

    departamento = seleccionar_departamento()
    if departamento is None:
        return

    departamento.agregar_empleado(empleado)
    try:
        filas = EmpleadoDAO.actualizar_departamento(empleado)
    except OperationalError:
        print("No se pudo acceder a la base de datos.")
    else:
        if filas == 1:
            print("Asignación guardada.")
        else:
            print("Consulta nuevamente para comprobar el resultado.")


def mostrar_departamento():
    id_dep = solicitar_id("ID del departamento: ")
    try:
        departamento = DepartamentoDAO.buscar_con_empleados(id_dep)
    except OperationalError:
        print("No se pudo acceder a la base de datos.")
        return

    if departamento is None:
        print("No existe ese departamento.")
        return

    print(departamento.nombre)
    if not departamento.empleados:
        print("Este departamento no tiene empleados.")
    for empleado in departamento.empleados:
        print(f"{empleado.id}: {empleado.nombre}")


# --- CRUD DE DEPARTAMENTO ---

def solicitar_nombre_departamento():
    while True:
        valor = input("Nombre del departamento: ")
        try:
            return Departamento.validar_nombre(valor)
        except ValueError as error:
            print(f"Nombre inválido: {error}")


def crear_departamento():
    nombre = solicitar_nombre_departamento()
    departamento = Departamento(nombre=nombre)
    try:
        DepartamentoDAO.insertar(departamento)
    except IntegrityError:
        print("No se pudo registrar: ese departamento ya existe.")
    except OperationalError:
        print("No se pudo acceder a la base de datos.")
    else:
        print(f"Departamento registrado. ID: {departamento.id}")


def listar_departamentos():
    try:
        departamentos = DepartamentoDAO.listar()
    except OperationalError:
        print("No se pudo acceder a la base de datos.")
        return

    if not departamentos:
        print("Todavía no hay departamentos registrados.")
    else:
        for dep in departamentos:
            print(f"{dep.id}: {dep.nombre}")


def actualizar_departamento():
    departamento = DepartamentoDAO.buscar_por_id(solicitar_id("ID del departamento: "))
    if departamento is None:
        print("No existe un departamento con ese ID.")
        return

    nuevo_nombre = solicitar_nombre_departamento()
    if nuevo_nombre == departamento.nombre:
        print("El nombre es el mismo; no hay cambios.")
        return

    departamento.nombre = nuevo_nombre
    try:
        filas = DepartamentoDAO.actualizar(departamento)
    except IntegrityError:
        print("No se pudo actualizar: ese nombre ya está registrado.")
    except OperationalError:
        print("No se pudo acceder a la base de datos.")
    else:
        if filas == 1:
            print("Departamento actualizado correctamente.")


def eliminar_departamento():
    departamento = DepartamentoDAO.buscar_por_id(solicitar_id("ID del departamento: "))
    if departamento is None:
        print("No existe un departamento con ese ID.")
        return

    print(f"Seleccionado: {departamento.id} - {departamento.nombre}")
    confirmar = input("¿Confirmas eliminar este departamento? (s/n): ").strip().lower()
    if confirmar != "s":
        print("Eliminación cancelada.")
        return

    try:
        filas = DepartamentoDAO.eliminar(departamento.id)
    except IntegrityError:
        print("No se puede eliminar: el departamento tiene empleados asociados.")
    except OperationalError:
        print("No se pudo acceder a la base de datos.")
    else:
        if filas == 1:
            print("Departamento eliminado correctamente.")


# --- MENÚ PRINCIPAL (CLASE 4 Y CLASE 5) ---

def menu_empleados():
    while True:
        print("\n--- MENÚ ECOTECH ---")
        print("1. Registrar empleado")
        print("2. Listar empleados")
        print("3. Buscar empleado por ID")
        print("4. Actualizar empleado")
        print("5. Eliminar empleado")
        print("6. Asignar departamento a empleado")
        print("7. Mostrar departamento y sus empleados")
        print("8. Crear departamento")
        print("9. Listar departamentos")
        print("10. Actualizar departamento")
        print("11. Eliminar departamento")
        print("0. Salir")
        opcion = input("Opción: ").strip()

        if opcion == "1":
            crear_empleado()
        elif opcion == "2":
            listar_empleados()
        elif opcion == "3":
            buscar_empleado()
        elif opcion == "4":
            actualizar_empleado()
        elif opcion == "5":
            eliminar_empleado()
        elif opcion == "6":
            asignar_departamento()
        elif opcion == "7":
            mostrar_departamento()
        elif opcion == "8":
            crear_departamento()
        elif opcion == "9":
            listar_departamentos()
        elif opcion == "10":
            actualizar_departamento()
        elif opcion == "11":
            eliminar_departamento()
        elif opcion == "0":
            break
        else:
            print("Elige una opción válida entre 0 y 11.")