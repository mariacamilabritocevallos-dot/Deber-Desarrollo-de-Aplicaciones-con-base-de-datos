from pymongo import MongoClient
from bson.objectid import ObjectId
import sys
import re

# ==========================
# Conexión a MongoDB
# ==========================
def connect_db():
    client = MongoClient("mongodb://localhost:27017/")
    db = client["clinicas_db"]
    return {
        "clinicas": db["clinicas"],
        "medicos": db["medicos"],
        "pacientes": db["pacientes"],
        "citas": db["citas"]
    }



# Insertar datos
# ==========================
def insertar_datos(collections):

    clinicas = collections["clinicas"]
    medicos = collections["medicos"]
    pacientes = collections["pacientes"]
    citas = collections["citas"]

    # Registrar clínica
    print("\n= REGISTRO DE CLÍNICA =")
    nombre = input("Nombre de la clínica: ").strip()
    direccion = input("Dirección: ").strip()
    telefono = input("Teléfono: ").strip()
    tipo = input("Tipo (General, Especializada...): ").strip()

    clinica_doc = {
        "nombre": nombre,
        "direccion": direccion,
        "telefono": telefono,
        "tipo": tipo
    }
    result = clinicas.insert_one(clinica_doc)
    clinica_id = result.inserted_id
    print(f"\nClínica registrada con ID {clinica_id}")

    # Registrar médico
    print("\n= REGISTRO DE MÉDICO =")
    nombre_m = input("Nombre del médico: ").strip()
    especialidad = input("Especialidad: ").strip()

    # Listar clínicas
    print("\nClínicas disponibles:")
    for c in clinicas.find():
        print(f"{c['_id']}: {c['nombre']}")

    seleccion = input(f"ID de la clínica para el médico (ENTER para usar {clinica_id}): ").strip()

    if seleccion == "":
        clinica_medico_id = clinica_id
    else:
        try:
            clinica_medico_id = ObjectId(seleccion)
        except Exception:
            print("ID inválido. Se usará la clínica recién creada.")
            clinica_medico_id = clinica_id

    medico_doc = {
        "nombre": nombre_m,
        "especialidad": especialidad,
        "clinica_id": clinica_medico_id
    }
    result = medicos.insert_one(medico_doc)
    medico_id = result.inserted_id
    print(f"Médico registrado con ID {medico_id}")

    # Registrar paciente
    print("\n= REGISTRO DE PACIENTE =")
    nombre_p = input("Nombre del paciente: ").strip()
    fecha_nac = input("Fecha de nacimiento (AAAA-MM-DD): ").strip()

    pac_doc = {
        "nombre": nombre_p,
        "fecha_nacimiento": fecha_nac
    }
    result = pacientes.insert_one(pac_doc)
    paciente_id = result.inserted_id
    print(f"Paciente registrado con ID {paciente_id}")

    # Registrar cita
    print("\n= REGISTRO DE CITA =")
    fecha = input("Fecha de la cita (AAAA-MM-DD HH:MM): ").strip()

    cita_doc = {
        "fecha": fecha,
        "medico_id": medico_id,
        "paciente_id": paciente_id
    }
    result = citas.insert_one(cita_doc)
    cita_id = result.inserted_id
    print(f"Cita registrada con ID {cita_id}")


# Ver datos
# ==========================
def ver_datos(collections):

    clinicas = collections["clinicas"]
    medicos = collections["medicos"]
    pacientes = collections["pacientes"]
    citas = collections["citas"]

    print("\n\n       DATOS REGISTRADOS")

    # CLÍNICAS
    print("\nCLÍNICAS:")
    lista = list(clinicas.find())
    if not lista:
        print("No hay clínicas registradas.")
    else:
        for c in lista:
            print(f"id: {c['_id']}, nombre: {c['nombre']}, dirección: {c['direccion']}, teléfono: {c['telefono']}, tipo: {c['tipo']}")

    # MÉDICOS
    print("\nMÉDICOS:")
    lista = list(medicos.find())
    if not lista:
        print("No hay médicos registrados.")
    else:
        for m in lista:
            clinica = clinicas.find_one({"_id": m["clinica_id"]})
            clinica_nom = clinica["nombre"] if clinica else "SIN CLÍNICA (ID no existe)"
            print(f"id: {m['_id']}, Médico: {m['nombre']}, Especialidad: {m['especialidad']}, Clínica: {clinica_nom}")

    # PACIENTES
    print("\nPACIENTES:")
    lista = list(pacientes.find())
    if not lista:
        print("No hay pacientes registrados.")
    else:
        for p in lista:
            print(f"id: {p['_id']}, Nombre: {p['nombre']}, Fecha nacimiento: {p['fecha_nacimiento']}")

    # CITAS
    print("\nCITAS:")
    lista = list(citas.find())
    if not lista:
        print("No hay citas registradas.")
    else:
        for c in lista:
            medico = medicos.find_one({"_id": c["medico_id"]})
            paciente = pacientes.find_one({"_id": c["paciente_id"]})
            print(f"Cita {c['_id']} - Fecha: {c['fecha']} - Médico: {medico['nombre']} - Paciente: {paciente['nombre']}")

    input("\nPresiona ENTER para volver al menú...")


# ELIMINAR DATOS
# ==========================
def eliminar_datos(collections):
    print("\n= ELIMINAR DATOS =")
    print("1. Eliminar clínica")
    print("2. Eliminar médico")
    print("3. Eliminar paciente")
    print("4. Eliminar cita")

    opcion = input("Seleccione opción: ")

    colecciones = ["clinicas", "medicos", "pacientes", "citas"]
    if opcion not in ["1", "2", "3", "4"]:
        print("Opción inválida.")
        return

    col = colecciones[int(opcion) - 1]
    id_eliminar = input("Ingrese el ID a eliminar: ")

    try:
        resultado = collections[col].delete_one({"_id": ObjectId(id_eliminar)})
        if resultado.deleted_count > 0:
            print("Eliminado correctamente.")
        else:
            print("No se encontró el registro.")
    except:
        print("ID inválido.")



# ACTUALIZAR DATOS
# ==========================
def actualizar_datos(collections):
    print("\n= ACTUALIZAR DATOS =")
    print("1. Clínica")
    print("2. Médico")
    print("3. Paciente")
    print("4. Cita")

    opcion = input("Seleccione: ")

    colecciones = ["clinicas", "medicos", "pacientes", "citas"]
    if opcion not in ["1", "2", "3", "4"]:
        print("Opción inválida.")
        return

    col = colecciones[int(opcion) - 1]
    id_mod = input("ID del documento a actualizar: ").strip()

    campo = input("Campo a actualizar: ").strip()
    valor = input("Nuevo valor: ").strip()

    try:
        result = collections[col].update_one({"_id": ObjectId(id_mod)}, {"$set": {campo: valor}})
        print("Actualizado correctamente." if result.modified_count > 0 else "No se encontró el documento.")
    except:
        print("ID inválido o campo incorrecto.")



# FILTRAR DATOS 
# ==========================
def filtrar_datos(collections):
    print("\n= FILTRAR DATOS =")
    print("1. Buscar clínicas por nombre")
    print("2. Buscar médicos por especialidad")
    print("3. Buscar pacientes por nombre")

    opcion = input("Seleccione: ").strip()

    if opcion not in ["1", "2", "3"]:
        print("Opción inválida.")
        return

    termino = input("Término a buscar: ").strip()
    if termino == "":
        print("No ingresaste ningún término.")
        return

    try:
        patron = re.compile(re.escape(termino), re.IGNORECASE)
    except re.error:
        print("Patrón inválido.")
        return

    # Buscar según opción
    if opcion == "1":  # Clínicas
        resultados = collections["clinicas"].find({"nombre": patron})
        encontrados = False
        for c in resultados:
            encontrados = True
            print(f"id: {c['_id']}, nombre: {c['nombre']}, dirección: {c['direccion']}, teléfono: {c['telefono']}, tipo: {c['tipo']}")
        if not encontrados:
            print("No se encontraron clínicas.")

    elif opcion == "2":  # Médicos
        resultados = collections["medicos"].find({"especialidad": patron})
        encontrados = False
        for m in resultados:
            encontrados = True
            clinica = collections["clinicas"].find_one({"_id": m["clinica_id"]})
            clinica_nom = clinica["nombre"] if clinica else "SIN CLÍNICA"
            print(f"id: {m['_id']}, nombre: {m['nombre']}, especialidad: {m['especialidad']}, clínica: {clinica_nom}")
        if not encontrados:
            print("No se encontraron médicos.")

    elif opcion == "3":  # Pacientes
        resultados = collections["pacientes"].find({"nombre": patron})
        encontrados = False
        for p in resultados:
            encontrados = True
            print(f"id: {p['_id']}, nombre: {p['nombre']}, fecha nacimiento: {p['fecha_nacimiento']}")
        if not encontrados:
            print("No se encontraron pacientes.")

    input("\nENTER para continuar...")



# Salir
# ==========================
def salir():
    print("\nSaliendo del programa...")
    sys.exit(0)



# Menú principal
# ==========================
def menu():
    collections = connect_db()

    while True:
        print("\n\n= MENÚ PRINCIPAL =")
        print("1. Insertar datos")
        print("2. Ver datos")
        print("3. Eliminar datos")
        print("4. Actualizar datos")
        print("5. Filtrar datos")
        print("6. Salir")

        opcion = input("\nSeleccione una opción: ").strip()

        if opcion == "1":
            insertar_datos(collections)
        elif opcion == "2":
            ver_datos(collections)
        elif opcion == "3":
            eliminar_datos(collections)
        elif opcion == "4":
            actualizar_datos(collections)
        elif opcion == "5":
            filtrar_datos(collections)
        elif opcion == "6":
            salir()
        else:
            print("Opción no válida.")


if __name__ == "__main__":
    menu()
