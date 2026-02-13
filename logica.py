class GestorTareas:
    def __init__(self):
        self._pila_deshacer = [] 

    def respaldar_eliminacion(self, tarea_data):
        """Guarda los datos de la tarea antes de borrarla"""
        self._pila_deshacer.append(tarea_data)

    def obtener_ultimo_respaldo(self):
        """Saca el último elemento de la pila (LIFO)"""
        if not self._pila_deshacer:
            return None
        return self._pila_deshacer.pop()