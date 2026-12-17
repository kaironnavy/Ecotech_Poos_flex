# EcoTech – Gestión de empleados, proyectos y horas (TI3021)

Aplicación de consola en Python con POO y capas (dominio, persistencia,
servicios y presentación). Funciona con **SQLite** y **MySQL**.

- **Versión base (commit `2ed02d5`):**
  - CRUD de empleados, departamentos y proyectos.
  - Inicio de sesión con bcrypt y roles `admin` y `empleado`.
  - Ficha laboral y reportes con herencia.
  - UF desde la API externa con respaldo local.
- **Ampliación: control de horas y cierre de proyectos:**
  - Asignación de empleados a proyectos.
  - Registro de horas, que queda **PENDIENTE**.
  - Revisión: aprobar o rechazar con motivo, y corregir y reenviar.
  - Cierre de proyecto con resumen de horas aprobadas.
  - Protección del cierre, también en los menús heredados.

## Requisitos

- Python 3.10 o superior (probado con 3.13).
- MySQL 8.0.16+ o MariaDB 10.4+ (opcional; SQLite viene con Python).

## Instalación

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows   (Linux/Mac: source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env            # Linux/Mac: cp .env.example .env  → luego edite .env
```

En `.env` defina el motor y las contraseñas de las cuentas de prueba
(`SEMILLA_CLAVE_ADMIN`, `SEMILLA_CLAVE_EMPLEADOS`). El archivo `.env` no se sube a GitHub.

### MySQL

```sql
CREATE DATABASE ecotech CHARACTER SET utf8mb4;
CREATE USER 'ecotech_app'@'localhost' IDENTIFIED BY '<su_clave>';
GRANT ALL ON ecotech.* TO 'ecotech_app'@'localhost';
```

En `.env`: `DB_ENGINE=mysql`, `DB_NAME=ecotech`, `DB_USER`, `DB_PASSWORD`.

## Ejecución (desde la carpeta raíz)

```bash
python src/main.py
```

Al iniciar, `crear_tablas()` crea lo que falte y, si la BD viene de la
versión anterior, le agrega las columnas nuevas de `proyecto` sin borrar datos.
Luego `cargar_semillas()` deja los datos ficticios:

| Usuario | Rol | Contraseña | Proyectos asignados |
|---|---|---|---|
| `admin` | admin | `SEMILLA_CLAVE_ADMIN` | — |
| `ana.torres` | empleado | `SEMILLA_CLAVE_EMPLEADOS` | 1 Sistema Solar, 2 Auditoría Energética |
| `luis.rojas` | empleado | `SEMILLA_CLAVE_EMPLEADOS` | 1 Sistema Solar |

Menú principal: las opciones 1 a 19 vienen de la versión base. Las nuevas son:

- **20. Registro de horas [Empleado]:** registrar, ver mis registros con su motivo, corregir y reenviar, eliminar un registro no aprobado.
- **21. Asignaciones, revisión y cierre [Admin]:** asignar empleados, ver pendientes, aprobar, rechazar con motivo, cerrar el proyecto y ver el resumen.

## Scripts SQL (carpeta `sql/`)

| Archivo | Uso |
|---|---|
| `sqlite_esquema.sql` / `mysql_esquema.sql` | Crean todas las tablas (BD nueva) |
| `sqlite_actualizacion.sql` / `mysql_actualizacion.sql` | Agregan estado, `cerrado_por` y `fecha_cierre` a `proyecto` en una BD de la versión anterior |

## Pruebas automáticas

```bash
python -m unittest discover -s tests -v                 # SQLite (BD temporal propia)
```

En MySQL, use una BD **de prueba** cuyo nombre contenga `test`:

```bash
set DB_ENGINE=mysql& set DB_NAME=ecotech_test& python -m unittest discover -s tests -v
```

Las 17 pruebas cubren:

- Los 6 casos mínimos del control de horas y del cierre.
- Seguridad: bcrypt e intento de inyección SQL.
- Los menús heredados.
- La API de la UF con respaldo local.
- La actualización de una BD de la versión anterior.

## Reglas principales y dónde están

| Regla | Código |
|---|---|
| Registro nuevo PENDIENTE; horas entre 0 y 24, fecha no futura y proyecto asignado | `dominio/registro_horas.py`, `servicios/horas.py` |
| Solo el admin revisa, y solo en proyectos activos | `servicios/revision.py`, `servicios/permisos.py` |
| El rechazo exige motivo; el empleado solo ve y corrige lo suyo | `RegistroHoras.rechazar`, `permisos.exigir_propietario` |
| Un aprobado no se modifica; se guarda la última decisión, quién y cuándo | `RegistroHoras.aprobar` y columnas de `registro_horas` |
| No se cierra con pendientes, pero sí con rechazados | `Proyecto.cerrar` y `ProyectoDAO.cerrar` (UPDATE condicionado) |
| El resumen suma solo aprobadas (0 si no hay) | `servicios/cierre.py`, `dominio/resumen_horas.py` |
| Un proyecto cerrado solo se consulta | `Proyecto.verificar_activo`, `servicios/proyectos.py` |
| Cambios de estado coherentes | `transaccion()` en `persistencia/conexion.py` y CHECK en la BD |
