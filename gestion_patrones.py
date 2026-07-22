import tkinter as tk
from tkinter import ttk, messagebox
from config import FUENTE, BLANCO
from data_manager import guardar_patrones


class VentanaGestionPatrones(tk.Toplevel):
    """
    Ventana emergente para la gestión dinámica de patrones:
    - Agregar patrón
    - Eliminar patrón
    - Modificar categoría
    - Modificar nivel de alerta
    """

    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.title("Gestión Dinámica de Patrones — EPN")
        self.geometry("680x450")
        self.minsize(620, 400)
        self.configure(bg="#F2F4F7")

        # Configurar como ventana modal
        self.transient(parent)
        self.grab_set()

        self._crear_interfaz()
        self._cargar_datos_tabla()

    def _crear_interfaz(self):
        # Cabecera superior
        header = tk.Frame(self, bg="#002060", padx=15, pady=12)
        header.pack(fill=tk.X)
        tk.Label(
            header, text="⚙️ Panel de Gestión Dinámica de Patrones",
            font=(FUENTE, 11, "bold"), fg=BLANCO, bg="#002060"
        ).pack(side=tk.LEFT)

        # Contenedor principal
        main_frame = tk.Frame(self, bg="#F2F4F7", padx=15, pady=15)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Columna Izquierda: Tabla de Patrones Existentes
        frame_tabla = tk.Frame(main_frame, bg="#F2F4F7")
        frame_tabla.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        columns = ("patron", "categoria", "alerta")
        self.tree = ttk.Treeview(frame_tabla, columns=columns, show="headings", height=13)
        self.tree.heading("patron", text="Patrón / Palabra Clave")
        self.tree.heading("categoria", text="Categoría")
        self.tree.heading("alerta", text="Alerta")

        self.tree.column("patron", width=150, anchor="w")
        self.tree.column("categoria", width=140, anchor="w")
        self.tree.column("alerta", width=80, anchor="center")

        scrollbar = ttk.Scrollbar(frame_tabla, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Vincular evento de selección
        self.tree.bind("<<TreeviewSelect>>", self._on_seleccionar_patron)

        # Columna Derecha: Formulario de Control y Edición
        frame_form = tk.Frame(main_frame, bg="white", padx=15, pady=15, relief="solid", bd=1)
        frame_form.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))

        tk.Label(frame_form, text="Detalle del Patrón", font=(FUENTE, 10, "bold"), bg="white", fg="#002060").pack(
            anchor="w", pady=(0, 10))

        tk.Label(frame_form, text="Palabra / Patrón:", font=(FUENTE, 9), bg="white").pack(anchor="w")
        self.entry_patron = tk.Entry(frame_form, font=(FUENTE, 9), width=22)
        self.entry_patron.pack(anchor="w", pady=(2, 8))

        tk.Label(frame_form, text="Categoría:", font=(FUENTE, 9), bg="white").pack(anchor="w")
        self.combo_categoria = ttk.Combobox(frame_form, values=[
            "Riesgo Académico", "Salud Mental", "Intención de abandono", "Desmotivación", "General"
        ], width=20, font=(FUENTE, 9))
        self.combo_categoria.pack(anchor="w", pady=(2, 8))
        self.combo_categoria.set("Riesgo Académico")

        tk.Label(frame_form, text="Nivel de Alerta:", font=(FUENTE, 9), bg="white").pack(anchor="w")
        self.combo_alerta = ttk.Combobox(frame_form, values=["Alto", "Medio", "Bajo"], width=20, font=(FUENTE, 9),
                                         state="readonly")
        self.combo_alerta.pack(anchor="w", pady=(2, 15))
        self.combo_alerta.set("Alto")

        # Botones de Acción funcionales
        tk.Button(
            frame_form, text="➕ Agregar Patrón", font=(FUENTE, 9, "bold"),
            bg="#0E703B", fg=BLANCO, width=20, relief="flat", cursor="hand2",
            command=self._agregar_patron
        ).pack(pady=3)

        tk.Button(
            frame_form, text="✏️ Modificar Patrón", font=(FUENTE, 9, "bold"),
            bg="#006CC1", fg=BLANCO, width=20, relief="flat", cursor="hand2",
            command=self._modificar_patron
        ).pack(pady=3)

        tk.Button(
            frame_form, text="🗑️ Eliminar Patrón", font=(FUENTE, 9, "bold"),
            bg="#C00000", fg=BLANCO, width=20, relief="flat", cursor="hand2",
            command=self._eliminar_patron
        ).pack(pady=3)

        tk.Button(
            frame_form, text="💾 Guardar y Cerrar", font=(FUENTE, 9, "bold"),
            bg="#2A2A2A", fg=BLANCO, width=20, relief="flat", cursor="hand2",
            command=self._guardar_y_cerrar
        ).pack(pady=(15, 3))

    def _cargar_datos_tabla(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        for p in self.controller.patrones_cache:
            self.tree.insert("", tk.END, values=(p.get("patron"), p.get("categoria"), p.get("alerta")))

    def _on_seleccionar_patron(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        item = self.tree.item(selected)
        values = item['values']
        if values:
            self.entry_patron.delete(0, tk.END)
            self.entry_patron.insert(0, values[0])
            self.combo_categoria.set(values[1])
            self.combo_alerta.set(values[2])

    def _agregar_patron(self):
        patron = self.entry_patron.get().strip().lower()
        categoria = self.combo_categoria.get().strip()
        alerta = self.combo_alerta.get().strip()

        if not patron:
            messagebox.showerror("Error", "El campo del patrón no puede estar vacío.", parent=self)
            return

        for p in self.controller.patrones_cache:
            if p.get("patron").lower() == patron:
                messagebox.showwarning("Advertencia", "Este patrón ya se encuentra registrado en el sistema.",
                                       parent=self)
                return

        nuevo = {"patron": patron, "categoria": categoria, "alerta": alerta}
        self.controller.patrones_cache.append(nuevo)
        guardar_patrones(self.controller.patrones_cache)
        self._cargar_datos_tabla()
        messagebox.showinfo("Éxito", f"Patrón '{patron}' agregado correctamente.", parent=self)
        self._limpiar_formulario()

    def _modificar_patron(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Selección requerida", "Selecciona un patrón de la tabla para modificar.",
                                   parent=self)
            return

        item = self.tree.item(selected)
        patron_antiguo = item['values'][0]

        nuevo_patron = self.entry_patron.get().strip().lower()
        nueva_categoria = self.combo_categoria.get().strip()
        nuevo_alerta = self.combo_alerta.get().strip()

        if not nuevo_patron:
            messagebox.showerror("Error", "El patrón no puede estar vacío.", parent=self)
            return

        for p in self.controller.patrones_cache:
            if p.get("patron").lower() == str(patron_antiguo).lower():
                p["patron"] = nuevo_patron
                p["categoria"] = nueva_categoria
                p["alerta"] = nuevo_alerta
                break

        guardar_patrones(self.controller.patrones_cache)
        self._cargar_datos_tabla()
        messagebox.showinfo("Éxito", "Patrón modificado correctamente.", parent=self)

    def _eliminar_patron(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Selección requerida", "Selecciona un patrón de la tabla para eliminar.",
                                   parent=self)
            return

        item = self.tree.item(selected)
        patron_a_eliminar = str(item['values'][0]).lower()

        if messagebox.askyesno("Confirmar eliminación", f"¿Estás seguro de eliminar el patrón '{patron_a_eliminar}'?",
                               parent=self):
            self.controller.patrones_cache = [
                p for p in self.controller.patrones_cache if p.get("patron").lower() != patron_a_eliminar
            ]
            guardar_patrones(self.controller.patrones_cache)
            self._cargar_datos_tabla()
            self._limpiar_formulario()
            messagebox.showinfo("Eliminado", "El patrón ha sido eliminado exitosamente del sistema.", parent=self)

    def _limpiar_formulario(self):
        self.entry_patron.delete(0, tk.END)
        self.combo_categoria.set("Riesgo Académico")
        self.combo_alerta.set("Alto")

    def _guardar_y_cerrar(self):
        guardar_patrones(self.controller.patrones_cache)
        messagebox.showinfo("Guardado", "Los cambios en los patrones han sido persistidos con éxito.", parent=self)
        self.destroy()