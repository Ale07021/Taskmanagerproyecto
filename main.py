import sys

from logica import GestorTareas
from database import insertar_usuario, obtener_usuarios, conectarDB

def menu_principal():
    gestor = GestorTareas()
    
    while True:
        print("\n--- SISTEMA GESTOR DE TAREAS (Hito 60%) ---")
        print("1. Registrar Usuario (Base de Datos)")
        print("2. Eliminar Tarea (Uso de Pila/Stack)")
        print("3. Deshacer Eliminación (LIFO)")
        print("4. Ver Lista de Usuarios (Consulta DB)")
        print("5. Salir")
        
        opcion = input("\nSeleccione una opción: ")
        
        if opcion == "1":
            print("\n--- Registro de Usuario ---")
            nombre = input("Nombre: ")
            email = input("Email: ")
            insertar_usuario(nombre, email)
            
        elif opcion == "2":
            print("\n--- Eliminar Tarea (Simulación para Pila) ---")
            id_t = input("ID de la tarea a eliminar: ")
            desc = input("Descripción de la tarea para respaldar: ")
            tarea_data = {"id": id_t, "descripcion": desc}
            gestor.eliminar_tarea_con_respaldo(tarea_data)
            print("Tarea movida a la pila de deshacer.")
            
        elif opcion == "3":
            recuperada = gestor.deshacer_eliminacion()
            if recuperada:
                print(f"\n[RESTAURADO]: Se recuperó la tarea: {recuperada['descripcion']}")
            else:
                print("\nLa pila está vacía. No hay nada que deshacer.")
                
        elif opcion == "4":
            print("\n--- CONSULTA DE USUARIOS REGISTRADOS ---")
            usuarios = obtener_usuarios()
            if usuarios:
                for u in usuarios:
                    print(f"ID: {u['id_usuario']} | Nombre: {u['nombre']} | Email: {u['email']}")
            else:
                print("No hay usuarios en la base de datos.")
                
        elif opcion == "5":
            print("Saliendo del sistema...")
            sys.exit()
            
        else:
            print("Opción no válida, intente de nuevo.")

if __name__ == "__main__":
    menu_principal()