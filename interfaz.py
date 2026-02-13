import tkinter as tk
from tkinter import messagebox, ttk
import database as db_logic
from logica import GestorTareas

class AppTarea:
    def __init__(self, root):
    
        self.root = root
        self.root.title("Task Master Pro")
        self.root.geometry("650x820")
        self.gestor = GestorTareas()
        self.usuario_id = None
        self.nombre_usuario = ""
        self.categorias_dict = {}

        
        self.frame_acceso = tk.Frame(root, pady=10)
        self.frame_acceso.pack(fill=tk.X)

        
        self.btn_ir_login = tk.Button(self.frame_acceso, text="🔑 Iniciar Sesión", 
                                      command=self.ventana_login, bg="#2196F3", 
                                      fg="white", width=15)
        self.btn_ir_login.pack(side=tk.LEFT, padx=20)

        
        self.btn_ir_registro = tk.Button(self.frame_acceso, text="📝 Registrarse", 
                                         command=self.ventana_registro, bg="#4CAF50", 
                                         fg="white", width=15)
        self.btn_ir_registro.pack(side=tk.LEFT, padx=5)

        
        self.btn_logout = tk.Button(self.frame_acceso, text="🚪 Cerrar Sesión", 
                                    command=self.cerrar_sesion, bg="#f44336", 
                                    fg="white", width=15)

        
        self.container_publico = tk.Frame(root)
        self.container_publico.pack(fill=tk.BOTH, expand=True)
        tk.Label(self.container_publico, text="USUARIOS REGISTRADOS", font=('Arial', 11, 'bold')).pack(pady=10)
        
        self.tree_usuarios = ttk.Treeview(self.container_publico, columns=("ID", "Nombre", "Email"), show='headings', height=10)
        self.tree_usuarios.heading("ID", text="ID"); self.tree_usuarios.heading("Nombre", text="Nombre"); self.tree_usuarios.heading("Email", text="Email")
        self.tree_usuarios.pack(pady=5, padx=20, fill=tk.BOTH)

        
        self.frame_privado = tk.Frame(root)
        
        
        tk.Label(self.frame_privado, text="TAREAS", font=('Arial', 16, 'bold'), fg="#333333").pack(pady=10)
        
        self.tree_tareas = ttk.Treeview(self.frame_privado, columns=("ID", "Desc", "Estado", "Cat"), show='headings', height=8)
        self.tree_tareas.heading("ID", text="ID"); self.tree_tareas.heading("Desc", text="Descripción")
        self.tree_tareas.heading("Estado", text="Estado"); self.tree_tareas.heading("Cat", text="Categoría")
        self.tree_tareas.pack(pady=5, padx=20, fill=tk.X)

        
        tk.Button(self.frame_privado, text="🔄 Cambiar Estado (Pendiente ↔ Completado)", 
                  command=self.ui_alternar_estado, bg="#009688", fg="white").pack(pady=5, padx=20, fill=tk.X)

        
        self.panel_gestion = tk.LabelFrame(self.frame_privado, text="Gestión de Tareas", padx=10, pady=10)
        self.panel_gestion.pack(pady=15, fill=tk.X, padx=20)
        
        tk.Label(self.panel_gestion, text="Descripción:", font=('Arial', 9, 'bold')).pack(anchor="w")
        self.ent_tarea_desc = tk.Entry(self.panel_gestion)
        self.ent_tarea_desc.pack(fill=tk.X, pady=5)
        
        tk.Label(self.panel_gestion, text="Categoría:", font=('Arial', 9, 'bold')).pack(anchor="w")
        self.combo_categorias = ttk.Combobox(self.panel_gestion, state="readonly")
        self.combo_categorias.pack(fill=tk.X, pady=5)

        
        tk.Button(self.panel_gestion, text="✚ Agregar Nueva Tarea", command=self.ui_agregar, bg="#4CAF50", fg="white").pack(fill=tk.X, pady=5)
        
        frame_lifo = tk.Frame(self.panel_gestion)
        frame_lifo.pack(fill=tk.X)
        tk.Button(frame_lifo, text="🗑 Eliminar de DB", command=self.ui_eliminar, bg="#f44336", fg="white").pack(side=tk.LEFT, expand=True, pady=5)
        tk.Button(frame_lifo, text="🔙 Deshacer Borrado", command=self.ui_deshacer, bg="#FF9800", fg="white").pack(side=tk.LEFT, expand=True, pady=5)

        
        tk.Button(root, text="❌ Salir del Programa", command=root.quit, bg="#333333", fg="white", width=20).pack(side=tk.BOTTOM, pady=20)

        self.actualizar_ui_usuarios()

    
    def ui_agregar(self):
        desc = self.ent_tarea_desc.get()
        cat_nom = self.combo_categorias.get()
        if desc and cat_nom:
            db_logic.guardar_tarea(desc, self.usuario_id, self.categorias_dict[cat_nom])
            self.ent_tarea_desc.delete(0, tk.END)
            self.actualizar_ui_tareas()

    def ui_eliminar(self):
        seleccion = self.tree_tareas.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Selecciona una tarea de la lista.")
            return

        
        item = self.tree_tareas.item(seleccion)['values']
        id_t = item[0] 
        desc = item[1]
        est  = item[2]
        cat_nom = item[3]
        cat_id = self.categorias_dict.get(cat_nom)

        
        self.gestor.respaldar_eliminacion({
            "id_tarea": id_t,
            "descripcion": desc,
            "id_usuario": self.usuario_id,
            "id_categoria": cat_id,
            "estado": est
        })

        
        if db_logic.eliminar_tarea_db(id_t):
            self.actualizar_ui_tareas()
            messagebox.showinfo("Éxito", f"Tarea '{desc}' eliminada.")

    def ui_deshacer(self):
        
        tarea = self.gestor.obtener_ultimo_respaldo()
        
        if tarea:
            
            db_logic.restaurar_tarea_con_id(
                tarea['id_tarea'], 
                tarea['descripcion'], 
                self.usuario_id, 
                tarea['id_categoria'],
                tarea['estado']
            )
            self.actualizar_ui_tareas()
            messagebox.showinfo("Restaurado", f"Se recuperó la tarea ID {tarea['id_tarea']} correctamente.")
        else:
            messagebox.showinfo("Pila vacía", "No hay tareas para restaurar.")

    def ui_alternar_estado(self):
        sel = self.tree_tareas.selection()
        if sel:
            item = self.tree_tareas.item(sel)['values']
            nuevo = "Completado" if item[2] == "Pendiente" else "Pendiente"
            db_logic.actualizar_estado_tarea(item[0], nuevo)
            self.actualizar_ui_tareas()

    def actualizar_ui_usuarios(self):
        for i in self.tree_usuarios.get_children(): self.tree_usuarios.delete(i)
        for u in db_logic.obtener_usuarios():
            self.tree_usuarios.insert("", tk.END, values=(u['id_usuario'], u['nombre'], u['email']))

    def actualizar_ui_tareas(self):
        for i in self.tree_tareas.get_children(): self.tree_tareas.delete(i)
        for t in db_logic.obtener_tareas_por_usuario(self.usuario_id):
            self.tree_tareas.insert("", tk.END, values=(t['id_tarea'], t['descripcion'], t['estado'], t['nombre_cat']))

    # --- CONTROL DE VISTAS ---
    def iniciar_sesion_vista(self):
        self.btn_ir_login.pack_forget(); self.btn_ir_registro.pack_forget(); self.container_publico.pack_forget()
        self.btn_logout.pack(side=tk.LEFT, padx=20); self.frame_privado.pack(fill=tk.BOTH, expand=True)
        
        cats = db_logic.obtener_categorias()
        self.categorias_dict = {c['nombre_cat']: c['id_categoria'] for c in cats}
        self.combo_categorias['values'] = list(self.categorias_dict.keys())
        if self.combo_categorias['values']: self.combo_categorias.current(0)
        self.actualizar_ui_tareas()

    def cerrar_sesion(self):
        self.frame_privado.pack_forget(); self.btn_logout.pack_forget()
        self.btn_ir_login.pack(side=tk.LEFT, padx=20); self.btn_ir_registro.pack(side=tk.LEFT, padx=5)
        self.container_publico.pack(fill=tk.BOTH, expand=True); self.usuario_id = None

    def ventana_login(self):
        v = tk.Toplevel(self.root); v.title("Acceso")
        v.geometry("300x220")
        tk.Label(v, text="Nombre:").pack(pady=5)
        ent_n = tk.Entry(v); ent_n.pack()
        tk.Label(v, text="Email:").pack(pady=5)
        ent_e = tk.Entry(v); ent_e.pack()
        def validar():
            u = next((u for u in db_logic.obtener_usuarios() if u['email'] == ent_e.get() and u['nombre'] == ent_n.get()), None)
            if u:
                self.usuario_id = u['id_usuario']; self.nombre_usuario = u['nombre']
                self.iniciar_sesion_vista(); v.destroy()
            else: messagebox.showerror("Error", "No coinciden los datos")
        tk.Button(v, text="Entrar", command=validar, bg="#2196F3", fg="white").pack(pady=15)

    def ventana_registro(self):
        v = tk.Toplevel(self.root); v.title("Registro de Usuario")
        v.geometry("300x200")
        tk.Label(v, text="Nombre:").pack(pady=5)
        ent_n = tk.Entry(v); ent_n.pack()
        tk.Label(v, text="Email:").pack(pady=5)
        ent_e = tk.Entry(v); ent_e.pack()
        tk.Button(v, text="Registrar", command=lambda: [db_logic.insertar_usuario(ent_n.get(), ent_e.get()), self.actualizar_ui_usuarios(), v.destroy()], bg="#4CAF50", fg="white").pack(pady=15)

if __name__ == "__main__":
    root = tk.Tk(); app = AppTarea(root); root.mainloop()