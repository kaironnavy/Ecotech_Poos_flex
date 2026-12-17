"""Menú del administrador: asignaciones, revisión de horas y cierre (opción 21)."""
from presentacion.utilidades import ejecutar, mostrar_registros, pedir_entero
from servicios import cierre, proyectos, revision
from persistencia.proyecto_dao import ProyectoDAO


def listar_proyectos_con_estado():
    """Lista los proyectos; los cerrados muestran la fecha y quién los cerró."""
    lista = ejecutar(ProyectoDAO.listar)
    if lista is None:
        return
    if not lista:
        print("Todavía no hay proyectos registrados.")
    for proyecto in lista:
        texto = f"{proyecto.id}: {proyecto.nombre} [{proyecto.estado}]"
        if not proyecto.esta_activo():
            quien = proyectos.nombre_de_usuario(proyecto.cerrado_por)
            texto += f" cerrado el {proyecto.fecha_cierre} por {quien}"
        print(texto)


def asignar(usuario_actual):
    """Pide empleado y proyecto y crea la asignación."""
    empleado_id = pedir_entero("ID del empleado: ")
    # Si el ID del empleado no es válido ya no se pide el proyecto
    proyecto_id = pedir_entero("ID del proyecto: ") if empleado_id else None
    if empleado_id and proyecto_id:
        ejecutar(lambda: proyectos.asignar_empleado(usuario_actual, empleado_id, proyecto_id),
                 "Empleado asignado al proyecto.")


def ver_asignados(usuario_actual):
    """Empleados asignados a un proyecto."""
    proyecto_id = pedir_entero("ID del proyecto: ")
    if proyecto_id is None:
        return
    filas = ejecutar(lambda: proyectos.empleados_asignados(usuario_actual, proyecto_id))
    if filas is not None:
        print("\n".join(f"{id_emp}: {nombre}" for id_emp, nombre in filas) or "Sin empleados asignados.")


def ver_pendientes(usuario_actual):
    """Registros de un proyecto que esperan revisión."""
    proyecto_id = pedir_entero("ID del proyecto: ")
    if proyecto_id is None:
        return
    registros = ejecutar(lambda: revision.pendientes(usuario_actual, proyecto_id))
    if registros is not None:
        mostrar_registros(registros, "Registros pendientes")


def ver_todos(usuario_actual):
    """Todos los registros de un proyecto, en cualquier estado."""
    proyecto_id = pedir_entero("ID del proyecto: ")
    if proyecto_id is None:
        return
    registros = ejecutar(lambda: revision.registros_del_proyecto(usuario_actual, proyecto_id))
    if registros is not None:
        mostrar_registros(registros, "Registros del proyecto")


def aprobar(usuario_actual):
    """Aprueba un registro pendiente."""
    registro_id = pedir_entero("ID del registro a aprobar: ")
    if registro_id is not None:
        ejecutar(lambda: revision.aprobar(usuario_actual, registro_id), "Registro APROBADO.")


def rechazar(usuario_actual):
    """Rechaza un registro pendiente; el motivo lo valida el dominio."""
    registro_id = pedir_entero("ID del registro a rechazar: ")
    if registro_id is None:
        return
    motivo = input("Motivo del rechazo: ")
    ejecutar(lambda: revision.rechazar(usuario_actual, registro_id, motivo), "Registro RECHAZADO.")


def cerrar(usuario_actual):
    """Cierra un proyecto después de confirmar. Falla si quedan pendientes."""
    proyecto_id = pedir_entero("ID del proyecto a cerrar: ")
    if proyecto_id is None:
        return
    confirmar = input("Un proyecto cerrado ya no admite cambios. ¿Confirmas? (s/n): ").strip().lower()
    if confirmar != "s":
        print("Cierre cancelado.")
        return
    ejecutar(lambda: cierre.cerrar_proyecto(usuario_actual, proyecto_id), "Proyecto CERRADO.")


def ver_resumen(usuario_actual):
    """Horas aprobadas por empleado y total del proyecto."""
    proyecto_id = pedir_entero("ID del proyecto: ")
    if proyecto_id is None:
        return
    resumen = ejecutar(lambda: cierre.resumen_horas(usuario_actual, proyecto_id))
    if resumen is not None:
        print(resumen.generar())


def menu_revision(usuario_actual):
    """Se entra por la opción 21, que exige rol admin; los servicios lo vuelven a revisar."""
    while True:
        print("\n--- ASIGNACIONES, REVISIÓN Y CIERRE DE PROYECTOS ---")
        print("1. Listar proyectos y su estado")
        print("2. Asignar empleado a proyecto")
        print("3. Ver empleados asignados a un proyecto")
        print("4. Ver registros pendientes de un proyecto")
        print("5. Aprobar registro")
        print("6. Rechazar registro (con motivo)")
        print("7. Cerrar proyecto")
        print("8. Resumen de horas aprobadas")
        print("9. Ver todos los registros de un proyecto")
        print("0. Volver")
        opcion = input("Opción: ").strip()
        if opcion == "1":
            listar_proyectos_con_estado()
        elif opcion == "2":
            asignar(usuario_actual)
        elif opcion == "3":
            ver_asignados(usuario_actual)
        elif opcion == "4":
            ver_pendientes(usuario_actual)
        elif opcion == "5":
            aprobar(usuario_actual)
        elif opcion == "6":
            rechazar(usuario_actual)
        elif opcion == "7":
            cerrar(usuario_actual)
        elif opcion == "8":
            ver_resumen(usuario_actual)
        elif opcion == "9":
            ver_todos(usuario_actual)
        elif opcion == "0":
            break
        else:
            print("Elige una opción entre 0 y 9.")
