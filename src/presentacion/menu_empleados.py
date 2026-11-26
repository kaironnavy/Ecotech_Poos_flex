import sqlite3
import pymysql
from dominio.empleado import Empleado
from dominio.departamento import Departamento
from dominio.proyecto import Proyecto
from persistencia.empleado_dao import EmpleadoDAO
from persistencia.departamento_dao import DepartamentoDAO
from persistencia.proyecto_dao import ProyectoDAO
from dominio.reporte import imprimir_reportes
from servicios.permisos import exigir_admin, exigir_sesion
from presentacion.menu_indicadores import menu_indicadores

IntegrityError = (sqlite3.IntegrityError, pymysql.err.IntegrityError)
OperationalError = (sqlite3.OperationalError, pymysql.err.OperationalError)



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


def solicitar_direccion():
    while True:
        valor = input("Dirección: ")
        try:
            return Empleado.validar_direccion(valor)
        except ValueError as error:
            print(f"Dirección inválida: {error}")


def solicitar_salario():
    while True:
        texto = input("Salario: ").strip()
        try:
            valor = float(texto)
            return Empleado.validar_salario(valor)
        except ValueError:
            print("Salario inválido: ingresa un número mayor que 0.")


def solicitar_fecha_contrato():
    while True:
        valor = input("Fecha de contrato (AAAA-MM-DD): ")
        try:
            return Empleado.validar_fecha_contrato(valor)
        except ValueError as error:
            print(f"Fecha inválida: {error}")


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



def crear_empleado():
    nombre = solicitar_nombre()
    correo = solicitar_correo()
    direccion = solicitar_direccion()
    salario = solicitar_salario()
    fecha_contrato = solicitar_fecha_contrato()
    empleado = Empleado(
        nombre=nombre,
        correo=correo,
        direccion=direccion,
        salario=salario,
        fecha_contrato=fecha_contrato,
    )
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
            print(
                f"{empleado.id}: {empleado.nombre} - {empleado.correo} | "
                f"Dir: {empleado.direccion} | Salario: {empleado.salario} | "
                f"Contrato: {empleado.fecha_contrato}"
            )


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
    nueva_direccion = solicitar_direccion()
    nuevo_salario = solicitar_salario()
    nueva_fecha_contrato = solicitar_fecha_contrato()

    if (
        nuevo_nombre == empleado.nombre
        and nuevo_correo == empleado.correo
        and nueva_direccion == empleado.direccion
        and nuevo_salario == empleado.salario
        and nueva_fecha_contrato == empleado.fecha_contrato
    ):
        print("Los datos son los mismos; no hay cambios.")
        return

    empleado.nombre = nuevo_nombre
    empleado.correo = nuevo_correo
    empleado.direccion = nueva_direccion
    empleado.salario = nuevo_salario
    empleado.fecha_contrato = nueva_fecha_contrato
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



def solicitar_nombre_proyecto():
    while True:
        valor = input("Nombre del proyecto: ")
        try:
            return Proyecto.validar_nombre(valor)
        except ValueError as error:
            print(f"Nombre inválido: {error}")


def crear_proyecto():
    nombre = solicitar_nombre_proyecto()
    proyecto = Proyecto(nombre=nombre)
    try:
        ProyectoDAO.insertar(proyecto)
    except OperationalError:
        print("No se pudo acceder a la base de datos.")
    else:
        print(f"Proyecto registrado. ID: {proyecto.id}")


def listar_proyectos():
    try:
        proyectos = ProyectoDAO.listar()
    except OperationalError:
        print("No se pudo acceder a la base de datos.")
        return

    if not proyectos:
        print("Todavía no hay proyectos registrados.")
    else:
        for proyecto in proyectos:
            print(f"{proyecto.id}: {proyecto.nombre}")


def buscar_proyecto():
    id_proyecto = solicitar_id("ID del proyecto: ")
    try:
        proyecto = ProyectoDAO.buscar_por_id(id_proyecto)
    except OperationalError:
        print("No se pudo acceder a la base de datos.")
        return

    if proyecto is None:
        print("No existe un proyecto con ese ID.")
    else:
        print(proyecto.mostrar_datos())


def actualizar_proyecto():
    proyecto = ProyectoDAO.buscar_por_id(solicitar_id("ID del proyecto: "))
    if proyecto is None:
        print("No existe un proyecto con ese ID.")
        return

    nuevo_nombre = solicitar_nombre_proyecto()
    if nuevo_nombre == proyecto.nombre:
        print("El nombre es el mismo; no hay cambios.")
        return

    proyecto.nombre = nuevo_nombre
    try:
        filas = ProyectoDAO.actualizar(proyecto)
    except OperationalError:
        print("No se pudo acceder a la base de datos.")
    else:
        if filas == 1:
            print("Proyecto actualizado correctamente.")


def eliminar_proyecto():
    proyecto = ProyectoDAO.buscar_por_id(solicitar_id("ID del proyecto: "))
    if proyecto is None:
        print("No existe un proyecto con ese ID.")
        return

    print(f"Seleccionado: {proyecto.id} - {proyecto.nombre}")
    confirmar = input("¿Confirmas eliminar este proyecto? (s/n): ").strip().lower()
    if confirmar != "s":
        print("Eliminación cancelada.")
        return

    try:
        filas = ProyectoDAO.eliminar(proyecto.id)
    except OperationalError:
        print("No se pudo acceder a la base de datos.")
    else:
        if filas == 1:
            print("Proyecto eliminado correctamente.")
def consultar_mi_ficha(usuario_actual):
    try:
        exigir_sesion(usuario_actual)
        empleado = EmpleadoDAO.buscar_por_id(usuario_actual["empleado_id"])
    except PermissionError as error:
        print(error)
        return
    except OperationalError:
        print("No se pudo acceder a la base de datos.")
        return

    if empleado is None:
        print("No se encontró la ficha laboral asociada a esta cuenta.")
    else:
        print(empleado.mostrar_datos())


def ver_reportes(usuario_actual):
    try:
        exigir_admin(usuario_actual)
    except PermissionError as error:
        print(error)
        return

    id_dep = solicitar_id("ID del departamento para reporte específico: ")
    empleados = EmpleadoDAO.listar()
    departamento = DepartamentoDAO.buscar_con_empleados(id_dep)
    if departamento is None:
        print("No existe ese departamento.")
        return
    imprimir_reportes(empleados, departamento)



def menu_empleados(usuario_actual):
    while True:
        print(f"\n--- MENÚ ECOTECH (Usuario: {usuario_actual['nombre_usuario']} | Rol: {usuario_actual['rol']}) ---")
        print("1. Registrar empleado [Admin]")
        print("2. Listar empleados [Admin]")
        print("3. Buscar empleado por ID [Admin]")
        print("4. Actualizar empleado [Admin]")
        print("5. Eliminar empleado [Admin]")
        print("6. Asignar departamento a empleado [Admin]")
        print("7. Mostrar departamento y sus empleados [Admin]")
        print("8. Crear departamento [Admin]")
        print("9. Listar departamentos [Admin]")
        print("10. Actualizar departamento [Admin]")
        print("11. Eliminar departamento [Admin]")
        print("12. Crear proyecto [Admin]")
        print("13. Listar proyectos [Admin]")
        print("14. Buscar proyecto por ID [Admin]")
        print("15. Actualizar proyecto [Admin]")
        print("16. Eliminar proyecto [Admin]")
        print("17. Consultar mi ficha laboral")
        print("18. Reportes de empleados (Polimorfismo) [Admin]")
        print("19. Indicadores económicos (UF)")
        print("0. Cerrar sesión")
        opcion = input("Opción: ").strip()

        if opcion == "17":
            consultar_mi_ficha(usuario_actual)
            continue
        if opcion == "19":
            menu_indicadores(usuario_actual)
            continue
        if opcion == "0":
            break

        try:
            exigir_admin(usuario_actual)
        except PermissionError as error:
            print(error)
            continue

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
        elif opcion == "12":
            crear_proyecto()
        elif opcion == "13":
            listar_proyectos()
        elif opcion == "14":
            buscar_proyecto()
        elif opcion == "15":
            actualizar_proyecto()
        elif opcion == "16":
            eliminar_proyecto()
        elif opcion == "18":
            ver_reportes(usuario_actual)
        else:
            print("Elige una opción válida entre 0 y 19.")