import sqlite3
import sys

DB = "clinicas.db"

def crear_tablas():
    con = sqlite3.connect(DB)
    cursor = con.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS clinicas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        direccion TEXT NOT NULL,
        telefono TEXT,
        tipo TEXT
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS medicos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        especialidad TEXT NOT NULL,
        clinica_id INTEGER,
        FOREIGN KEY(clinica_id) REFERENCES clinicas(id)
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS pacientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        fecha_nacimiento TEXT
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS citas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha TEXT NOT NULL,
        medico_id INTEGER,
        paciente_id INTEGER,
        FOREIGN KEY(medico_id) REFERENCES medicos(id),
        FOREIGN KEY(paciente_id) REFERENCES pacientes(id)
    );
    """)

    con.commit()
    con.close()


# Insertar datos

def insertar_datos():

    # Insertar clínica
    with sqlite3.connect(DB) as con:
        cursor = con.cursor()

        print("\n= REGISTRO DE CLÍNICA =")
        nombre_clinica = input("Nombre de la clínica: ").strip()
        direccion = input("Dirección: ").strip()
        telefono = input("Teléfono: ").strip()
        tipo = input("Tipo (General, Especializada, etc.): ").strip()

        cursor.execute("""
            INSERT INTO clinicas(nombre, direccion, telefono, tipo)
            VALUES (?, ?, ?, ?)
        """, (nombre_clinica, direccion, telefono, tipo))

        clinica_id = cursor.lastrowid
        print(f"\nClínica registrada con ID {clinica_id}")

    # Insertar médico (permitir elegir clínica existente o usar la recién creada)
    with sqlite3.connect(DB) as con:
        cursor = con.cursor()

        print("\n= REGISTRO DE MÉDICO =")
        nombre_medico = input("Nombre del médico: ").strip()
        especialidad = input("Especialidad: ").strip()

        # Mostrar clínicas para elegir
        cursor.execute("SELECT id, nombre FROM clinicas")
        clinicas = cursor.fetchall()
        print("\nClínicas disponibles:")
        for c in clinicas:
            print(f"{c[0]}: {c[1]}")

        seleccion = input(f"ID de la clínica para este médico (ENTER para usar {clinica_id}): ").strip()
        if seleccion == "":
            seleccion_id = clinica_id
        else:
            try:
                seleccion_id = int(seleccion)
            except ValueError:
                print("Entrada inválida. Se usará la clínica recién creada.")
                seleccion_id = clinica_id

        cursor.execute("""
            INSERT INTO medicos(nombre, especialidad, clinica_id)
            VALUES (?, ?, ?)
        """, (nombre_medico, especialidad, seleccion_id))

        medico_id = cursor.lastrowid
        print(f"Médico registrado con ID {medico_id}")

    # Insertar paciente
    with sqlite3.connect(DB) as con:
        cursor = con.cursor()

        print("\n= REGISTRO DE PACIENTE =")
        nombre_paciente = input("Nombre del paciente: ").strip()
        fecha_nac = input("Fecha de nacimiento (AAAA-MM-DD): ").strip()

        cursor.execute("""
            INSERT INTO pacientes(nombre, fecha_nacimiento)
            VALUES (?, ?)
        """, (nombre_paciente, fecha_nac))

        paciente_id = cursor.lastrowid
        print(f"Paciente registrado con ID {paciente_id}")

    # Insertar cita
    with sqlite3.connect(DB) as con:
        cursor = con.cursor()

        print("\n= REGISTRO DE CITA =")
        fecha_cita = input("Fecha de la cita (AAAA-MM-DD HH:MM): ").strip()

        cursor.execute("""
            INSERT INTO citas(fecha, medico_id, paciente_id)
            VALUES (?, ?, ?)
        """, (fecha_cita, medico_id, paciente_id))

        cita_id = cursor.lastrowid
        print(f"Cita registrada con ID {cita_id}")


# Ver datos 

def ver_datos():
    print("\n\n")
    print("       DATOS REGISTRADOS")


    # Mostrar clínicas
    with sqlite3.connect(DB) as con:
        cursor = con.cursor()
        cursor.execute("SELECT id, nombre, direccion, telefono, tipo FROM clinicas")
        data = cursor.fetchall()

        print("\nCLÍNICAS:")
        if not data:
            print("No hay clínicas registradas.")
        else:
            for d in data:
                # d = (id, nombre, direccion, telefono, tipo)
                print(f"id: {d[0]}, nombre: {d[1]}, dirección: {d[2]}, teléfono: {d[3]}, tipo: {d[4]}")

    # Mostrar médicos
    with sqlite3.connect(DB) as con:
        cursor = con.cursor()
        cursor.execute("""
            SELECT m.id, m.nombre, m.especialidad, c.nombre
            FROM medicos m
            LEFT JOIN clinicas c ON m.clinica_id = c.id
        """)
        medicos = cursor.fetchall()

        print("\nMÉDICOS:")
        if not medicos:
            print("No hay médicos registrados.")
        else:
            for m in medicos:
                print(f"id: {m[0]}, Médico: {m[1]}, Especialidad: {m[2]}, Clínica: {m[3]}")

    # Mostrar pacientes
    with sqlite3.connect(DB) as con:
        cursor = con.cursor()
        cursor.execute("SELECT id, nombre, fecha_nacimiento FROM pacientes")
        pacientes = cursor.fetchall()

        print("\nPACIENTES:")
        if not pacientes:
            print("No hay pacientes registrados.")
        else:
            for p in pacientes:
                print(f"id: {p[0]}, Nombre: {p[1]}, Fecha nacimiento: {p[2]}")

    # Mostrar citas
    with sqlite3.connect(DB) as con:
        cursor = con.cursor()
        cursor.execute("""
            SELECT c.id, c.fecha, m.nombre, p.nombre
            FROM citas c
            LEFT JOIN medicos m ON c.medico_id = m.id
            LEFT JOIN pacientes p ON c.paciente_id = p.id
            ORDER BY c.fecha
        """)
        citas = cursor.fetchall()

        print("\nCITAS:")
        if not citas:
            print("No hay citas registradas.")
        else:
            for cit in citas:
                print(f"Cita {cit[0]} - Fecha: {cit[1]} - Médico: {cit[2]} - Paciente: {cit[3]}")

    input("\nPresiona ENTER para volver al menú...")

# Salir

def salir():
    print("\nSaliendo del programa...")
    sys.exit(0)


# Menú principal
# 
def menu():
    crear_tablas()

    while True:
        try:
            print("\n\n= MENÚ PRINCIPAL =")
            print("1. Insertar datos")
            print("2. Ver datos")
            print("3. Salir")

            opcion = input("\nSeleccione una opción: ").strip()

            if opcion == "1":
                insertar_datos()
            elif opcion == "2":
                ver_datos()
            elif opcion == "3":
                salir()
            else:
                print("Opción no válida. Intente de nuevo.")
        except KeyboardInterrupt:
            print("\nInterrupción por teclado. Saliendo...")
            break

if __name__ == "__main__":
    menu()
