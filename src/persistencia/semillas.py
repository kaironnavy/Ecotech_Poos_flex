import os
import sys

# Permite ejecutar este archivo directamente (python src/persistencia/semillas.py)
RUTA_SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if RUTA_SRC not in sys.path:
    sys.path.insert(0, RUTA_SRC)

from dominio.departamento import Departamento
from dominio.empleado import Empleado
from dominio.proyecto import Proyecto
from persistencia.crear_bd import crear_tablas
from persistencia.departamento_dao import DepartamentoDAO
from persistencia.empleado_dao import EmpleadoDAO
from persistencia.proyecto_dao import ProyectoDAO
from persistencia.usuario_dao import UsuarioDAO
from servicios.autenticacion import registrar_usuario


def cargar_semillas():
    crear_tablas()

    nombres_departamentos = ["Soporte", "Desarrollo", "Recursos Humanos"]
    departamentos_existentes = {d.nombre.lower(): d for d in DepartamentoDAO.listar()}

    for nombre_dep in nombres_departamentos:
        clave = nombre_dep.lower()
        if clave not in departamentos_existentes:
            nuevo_dep = DepartamentoDAO.insertar(Departamento(nombre=nombre_dep))
            departamentos_existentes[clave] = nuevo_dep

    datos_empleados = [
        ("Camila Silva", "admin@ecotech.cl", "Av. Balmaceda 1200", 1500000.0, "2026-03-01", "desarrollo"),
        ("Ana Torres", "ana@ecotech.cl", "Los Carrera 450", 950000.0, "2026-05-15", "soporte"),
        ("Luis Rojas", "luis@ecotech.cl", "Av. Francisco de Aguirre 320", 880000.0, "2026-06-10", "soporte"),
        ("Javiera Díaz", "javiera@ecotech.cl", "Regimiento Arica 740", 1100000.0, "2026-07-20", "recursos humanos"),
    ]
    empleados_existentes = {e.correo.lower(): e for e in EmpleadoDAO.listar()}

    for nombre, correo, direccion, salario, fecha_contrato, clave_dep in datos_empleados:
        clave_correo = correo.lower()
        if clave_correo not in empleados_existentes:
            emp = Empleado(
                nombre=nombre,
                correo=correo,
                direccion=direccion,
                salario=salario,
                fecha_contrato=fecha_contrato,
            )
            EmpleadoDAO.insertar(emp)
            dep = departamentos_existentes.get(clave_dep)
            if dep is not None:
                dep.agregar_empleado(emp)
                EmpleadoDAO.actualizar_departamento(emp)
            empleados_existentes[clave_correo] = emp

    nombres_proyectos = ["Sistema Solar", "Auditoría Energética"]
    proyectos_existentes = {p.nombre.lower(): p for p in ProyectoDAO.listar()}

    for nombre_proy in nombres_proyectos:
        clave = nombre_proy.lower()
        if clave not in proyectos_existentes:
            nuevo_proy = ProyectoDAO.insertar(Proyecto(nombre=nombre_proy))
            proyectos_existentes[clave] = nuevo_proy

    datos_usuarios = [
        ("admin", "Admin123", "admin@ecotech.cl", "admin"),
        ("ana.torres", "Ana12345", "ana@ecotech.cl", "empleado"),
    ]

    for nombre_usuario, clave, correo_emp, rol in datos_usuarios:
        if UsuarioDAO.buscar_por_nombre(nombre_usuario) is None:
            emp = empleados_existentes.get(correo_emp.lower())
            if emp is not None:
                registrar_usuario(
                    nombre_usuario=nombre_usuario,
                    clave=clave,
                    empleado_id=emp.id,
                    rol=rol,
                )


if __name__ == "__main__":
    cargar_semillas()
    departamentos = DepartamentoDAO.listar()
    empleados = EmpleadoDAO.listar()
    proyectos = ProyectoDAO.listar()
    print("Semillas ejecutadas correctamente.")
    print(f"Total departamentos: {len(departamentos)} -> {[(d.id, d.nombre) for d in departamentos]}")
    print(f"Total empleados: {len(empleados)} -> {[(e.id, e.nombre) for e in empleados]}")
    print(f"Total proyectos: {len(proyectos)} -> {[(p.id, p.nombre) for p in proyectos]}") 