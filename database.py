import sqlite3
import os  
import sys

def obtener_ruta_recurso(nombre_archivo):
    
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, nombre_archivo)
    return os.path.join(os.path.abspath("."), nombre_archivo)


DB_URL = obtener_ruta_recurso("task_master.db")

def conectarDB():
    try:
        
        db = sqlite3.connect(DB_URL)
        db.execute("PRAGMA foreign_keys = ON;")
        db.row_factory = sqlite3.Row
        return db
    except Exception as e:
        print(f"Error de conexión: {e}")
        return None

def obtener_usuarios():
    db = conectarDB()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM Usuarios")
    res = cursor.fetchall()
    db.close()
    return res

def insertar_usuario(nombre, email):
    db = conectarDB()
    db.execute("INSERT INTO Usuarios (nombre, email) VALUES (?, ?)", (nombre, email))
    db.commit()
    db.close()

def obtener_categorias():
    db = conectarDB()
    cursor = db.execute("SELECT id_categoria, nombre_cat FROM Categorias")
    res = cursor.fetchall()
    db.close()
    return res

def obtener_tareas_por_usuario(id_usuario):
    db = conectarDB()
    query = """
        SELECT T.id_tarea, T.descripcion, T.estado, C.nombre_cat 
        FROM Tareas T 
        LEFT JOIN Categorias C ON T.id_categoria = C.id_categoria
        WHERE T.id_usuario = ?
    """
    cursor = db.execute(query, (id_usuario,))
    res = cursor.fetchall()
    db.close()
    return res

def guardar_tarea(descripcion, id_usuario, id_categoria):
    db = conectarDB()
    db.execute("INSERT INTO Tareas (descripcion, id_usuario, id_categoria, estado) VALUES (?, ?, ?, 'Pendiente')", 
               (descripcion, id_usuario, id_categoria))
    db.commit()
    db.close()

def eliminar_tarea_db(id_tarea):
    db = conectarDB() 
    if db:
        
        db.execute("DELETE FROM Tareas WHERE id_tarea = ?", (id_tarea,)) 
        cambios = db.total_changes 
        db.commit() 
        db.close() 
        return cambios > 0 
    return False

def restaurar_tarea_con_id(id_tarea, descripcion, id_usuario, id_categoria, estado):
    db = conectarDB() 
    if db:
        
        db.execute("""
            INSERT INTO Tareas (id_tarea, descripcion, id_usuario, id_categoria, estado) 
            VALUES (?, ?, ?, ?, ?)
        """, (id_tarea, descripcion, id_usuario, id_categoria, estado)) 
        db.commit() 
        db.close() 
        
def actualizar_estado_tarea(id_tarea, nuevo_estado):
    db = conectarDB()
    db.execute("UPDATE Tareas SET estado = ? WHERE id_tarea = ?", (nuevo_estado, id_tarea))
    db.commit()
    db.close()