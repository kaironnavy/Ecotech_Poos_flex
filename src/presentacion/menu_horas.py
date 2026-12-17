"""Menú del empleado para registrar y revisar sus horas (opción 20)."""
from presentacion.utilidades import ejecutar, mostrar_registros, pedir_entero, pedir_horas
from servicios import horas


def ver_mis_proyectos(usuario_actual):
    """Proyectos donde está asignado el empleado."""
    # ejecutar() llama al servicio y, si hay error, lo muestra y retorna None
    proyectos = ejecutar(lambda: horas.mis_proyectos(usuario_actual))
    if proyectos is None:
        return
    if not proyectos:
        print("No tienes proyectos asignados.")
    for proyecto in proyectos:
        print(f"{proyecto.id}: {proyecto.nombre} [{proyecto.estado}]")


def registrar(usuario_actual):
    """Pide los datos y registra las horas; quedan PENDIENTES de revisión."""
    proyecto_id = pedir_entero("ID del proyecto: ")
    if proyecto_id is None:
        return
    fecha = input("Fecha (AAAA-MM-DD): ")
    cantidad = pedir_horas()
    if cantidad is None:
        return
    descripcion = input("Descripción: ")
    ejecutar(
        lambda: horas.registrar_horas(usuario_actual, proyecto_id, fecha, cantidad, descripcion),
        "Registro guardado. Estado: PENDIENTE de revisión.",
    )


def ver_mis_registros(usuario_actual):
    """Registros del empleado con su estado y el motivo si fue rechazado."""
    registros = ejecutar(lambda: horas.mis_registros(usuario_actual))
    if registros is not None:
        mostrar_registros(registros, "Mis registros de horas")


def corregir(usuario_actual):
    """Corrige un registro rechazado y lo reenvía a revisión."""
    registro_id = pedir_entero("ID del registro rechazado: ")
    if registro_id is None:
        return
    fecha = input("Nueva fecha (AAAA-MM-DD): ")
    cantidad = pedir_horas("Nuevas horas: ")
    if cantidad is None:
        return
    descripcion = input("Nueva descripción: ")
    ejecutar(
        lambda: horas.corregir_y_reenviar(usuario_actual, registro_id, fecha, cantidad, descripcion),
        "Registro corregido y reenviado. Estado: PENDIENTE.",
    )


def eliminar(usuario_actual):
    """Elimina un registro que no esté aprobado, después de confirmar."""
    registro_id = pedir_entero("ID del registro: ")
    if registro_id is None:
        return
    confirmar = input("¿Confirmas eliminar este registro? (s/n): ").strip().lower()
    if confirmar != "s":
        print("Eliminación cancelada.")
        return
    ejecutar(lambda: horas.eliminar_registro(usuario_actual, registro_id), "Registro eliminado.")


def menu_horas(usuario_actual):
    """Solo para cuentas de empleado; el admin revisa desde la opción 21."""
    if usuario_actual.get("rol") != "empleado":
        print("El registro de horas es para cuentas de empleado. El administrador revisa en la opción 21.")
        return
    while True:
        print("\n--- REGISTRO DE HORAS ---")
        print("1. Ver mis proyectos asignados")
        print("2. Registrar horas")
        print("3. Ver mis registros (estado, motivo y última decisión)")
        print("4. Corregir y reenviar un registro rechazado")
        print("5. Eliminar un registro no aprobado")
        print("0. Volver")
        opcion = input("Opción: ").strip()
        if opcion == "1":
            ver_mis_proyectos(usuario_actual)
        elif opcion == "2":
            registrar(usuario_actual)
        elif opcion == "3":
            ver_mis_registros(usuario_actual)
        elif opcion == "4":
            corregir(usuario_actual)
        elif opcion == "5":
            eliminar(usuario_actual)
        elif opcion == "0":
            break
        else:
            print("Elige una opción entre 0 y 5.")
