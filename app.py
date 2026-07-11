# app.py
# Sistema de Detección Temprana de Riesgos Académicos y Bienestar Estudiantil - EPN
# Módulo GUI Principal - Arquitectura Multi-Vista Limpia

import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# IMPORTACIONES MODULARES INSTITUCIONALES
from usuario import Usuario
from benchmarking import ejecutar_benchmark


class SistemaBienestarApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("EPN - Sistema de Seguridad y Bienestar Estudiantil")
        self.geometry("1280x780")
        self.minsize(1100, 700)
        self.configure(bg="#F4F6F9")

        # Identidad Cromática Institucional EPN
        self.azul_epn = "#003366"
        self.dorado_epn = "#D4AF37"
        self.texto_oscuro = "#2D3748"
        self.texto_mutado = "#718096"

        # Estado Global de la Sesión Activa
        self.usuario_actual = None

        # Base de Datos de Usuarios Simulada utilizando la Clase Usuario Externa
        self.base_usuarios = {
            "andy.cabrera": Usuario("andy.cabrera", "eda22026", "Andy Cabrera", "Coordinador de Bienestar"),
            "edison.epn": Usuario("edison.epn", "estudiante123", "Edison Campoverde", "Estudiante del Campus")
        }

        # Estructuras de datos globales para Analítica
        self.datos_alertas = [
            {"mensaje": "No entiendo nada de la materia y creo que voy a retirarme.", "patron": "retirarme",
             "categoria": "Intención de abandono", "alerta": "Alto",
             "sugerencia": "Derivar a tutor académico y bienestar estudiantil"},
            {"mensaje": "Tengo demasiadas tareas y no puedo dormir por estudiar.", "patron": "no puedo dormir",
             "categoria": "Estrés académico", "alerta": "Medio",
             "sugerencia": "Recomendar talleres de manejo del tiempo"},
            {"mensaje": "Necesito ayuda urgente, el estres no me deja avanzar.", "patron": "ayuda",
             "categoria": "Solicitud de ayuda", "alerta": "Medio",
             "sugerencia": "Agendar tutoría académica prioritaria"}
        ]
        self.tiempos_acumulados = {"KMP": [42.1], "Boyer-Moore": [24.5]}

        # Contenedor maestro para el intercambio de pantallas (Frames)
        self.contenedor_principal = tk.Frame(self, bg="#F4F6F9")
        self.contenedor_principal.pack(fill=tk.BOTH, expand=True)

        self.configurar_estilos_globales()
        self.pantallas = {}

        # Inicializar y registrar las vistas de la aplicación
        for ClasePantalla in (PantallaLogin, PanelEstudiante, DashboardCoordinador):
            nombre_vista = ClasePantalla.__name__
            vista = ClasePantalla(parent=self.contenedor_principal, controller=self)
            self.pantallas[nombre_vista] = vista
            vista.grid(row=0, column=0, sticky="nsew")

        self.contenedor_principal.grid_rowconfigure(0, weight=1)
        self.contenedor_principal.grid_columnconfigure(0, weight=1)

        # Arrancar en el Login institucional
        self.mostrar_pantalla("PantallaLogin")

    def configurar_estilos_globales(self):
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("Treeview", background="white", foreground=self.texto_oscuro, rowheight=32,
                             fieldbackground="white", font=("Segoe UI", 10))
        self.style.configure("Treeview.Heading", background=self.azul_epn, foreground="white",
                             font=("Segoe UI", 10, "bold"), borderwidth=0, padding=5)
        self.style.map("Treeview.Heading", background=[('active', self.azul_epn)], foreground=[('active', 'white')])
        self.style.map("Treeview", background=[('selected', '#E2E8F0')], foreground=[('selected', self.texto_oscuro)])
        self.style.configure("TCombobox", arrowsize=12, background="white")

    def mostrar_pantalla(self, nombre_vista):
        vista = self.pantallas[nombre_vista]
        if hasattr(vista, "al_mostrar_pantalla"):
            vista.al_mostrar_pantalla()
        vista.tkraise()


# ==================================================================
# VISTA 1: PANTALLA DE ACCESO CONTROLADO (LOGIN)
# ==================================================================
class PantallaLogin(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#F4F6F9")
        self.controller = controller

        card_login = tk.Frame(self, bg="white", bd=0, highlightbackground="#E2E8F0", highlightthickness=1)
        card_login.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=420, height=520)

        top_bar = tk.Frame(card_login, bg=controller.azul_epn, height=6)
        top_bar.pack(fill=tk.X, side=tk.TOP)

        lbl_brand = tk.Label(card_login, text="POLITÉCNICA", fg=controller.azul_epn, bg="white",
                             font=("Segoe UI", 20, "bold"))
        lbl_brand.pack(pady=(35, 2))

        lbl_welcome = tk.Label(card_login, text="Sistema de Detección Temprana y Analítica", fg=controller.texto_mutado,
                               bg="white", font=("Segoe UI", 10))
        lbl_welcome.pack(pady=(0, 25))

        lbl_user = tk.Label(card_login, text="Nombre de Usuario", fg=controller.texto_oscuro, bg="white",
                            font=("Segoe UI", 9, "bold"))
        lbl_user.pack(anchor=tk.W, padx=40, pady=(10, 2))

        self.ent_usuario = tk.Entry(card_login, font=("Segoe UI", 11), bg="#F8FAFC", fg=controller.texto_oscuro,
                                    relief="flat", highlightbackground="#CBD5E1", highlightthickness=1)
        self.ent_usuario.pack(fill=tk.X, padx=40, ipady=6)
        self.ent_usuario.insert(0, "andy.cabrera")

        lbl_pass = tk.Label(card_login, text="Contraseña institucional", fg=controller.texto_oscuro, bg="white",
                            font=("Segoe UI", 9, "bold"))
        lbl_pass.pack(anchor=tk.W, padx=40, pady=(15, 2))

        self.ent_password = tk.Entry(card_login, font=("Segoe UI", 11), bg="#F8FAFC", fg=controller.texto_oscuro,
                                     show="*", relief="flat", highlightbackground="#CBD5E1", highlightthickness=1)
        self.ent_password.pack(fill=tk.X, padx=40, ipady=6)
        self.ent_password.insert(0, "eda22026")

        lbl_rol = tk.Label(card_login, text="Rol del Sistema", fg=controller.texto_oscuro, bg="white",
                           font=("Segoe UI", 9, "bold"))
        lbl_rol.pack(anchor=tk.W, padx=40, pady=(15, 2))

        self.cmb_rol = ttk.Combobox(card_login, values=["Coordinador de Bienestar", "Estudiante del Campus"],
                                    state="readonly", font=("Segoe UI", 10))
        self.cmb_rol.pack(fill=tk.X, padx=40, ipady=4)
        self.cmb_rol.set("Coordinador de Bienestar")

        btn_acceder = tk.Button(card_login, text="Iniciar Sesión Seguro", bg=controller.azul_epn, fg="white",
                                font=("Segoe UI", 11, "bold"), activebackground=controller.dorado_epn,
                                activeforeground=controller.azul_epn, bd=0, cursor="hand2",
                                command=self.validar_credenciales)
        btn_acceder.pack(fill=tk.X, padx=40, pady=(35, 0), ipady=8)

        lbl_footer = tk.Label(card_login, text="Escuela Politécnica Nacional • 2026", fg=controller.texto_mutado,
                              bg="white", font=("Segoe UI", 8))
        lbl_footer.pack(side=tk.BOTTOM, pady=20)

    def validar_credenciales(self):
        username = self.ent_usuario.get().strip()
        clave = self.ent_password.get().strip()
        rol_declarado = self.cmb_rol.get()

        if not username or not clave:
            messagebox.showwarning("Control de Seguridad",
                                   "Por favor, complete todos los campos de credenciales requeridos.")
            return

        usuario_obj = self.controller.base_usuarios.get(username)

        if usuario_obj and usuario_obj.verificar_credenciales(clave):
            if usuario_obj.rol != rol_declarado:
                messagebox.showerror("Error de Autenticación",
                                     f"El usuario ingresado no posee el rol asignado de '{rol_declarado}'.")
                return

            self.controller.usuario_actual = usuario_obj

            if usuario_obj.rol == "Coordinador de Bienestar":
                self.controller.mostrar_pantalla("DashboardCoordinador")
            else:
                self.controller.mostrar_pantalla("PanelEstudiante")
        else:
            messagebox.showerror("Error de Autenticación", "Nombre de usuario o contraseña institucional incorrectos.")


# ==================================================================
# VISTA 2: PANEL DEL ESTUDIANTE
# ==================================================================
class PanelEstudiante(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#F4F6F9")
        self.controller = controller

        self.header = tk.Frame(self, bg=controller.azul_epn, height=65)
        self.header.pack(fill=tk.X, side=tk.TOP)
        self.header.pack_propagate(False)

        self.lbl_saludo = tk.Label(self.header, text="PANEL DEL ESTUDIANTE", fg="white", bg=controller.azul_epn,
                                   font=("Segoe UI", 12, "bold"))
        self.lbl_saludo.pack(side=tk.LEFT, padx=25, pady=18)

        btn_logout = tk.Button(self.header, text="🚪 Cerrar Sesión", bg="#2D3748", fg="white", bd=0,
                               font=("Segoe UI", 9, "bold"), cursor="hand2", padx=15, pady=5,
                               command=self.ejecutar_logout)
        btn_logout.pack(side=tk.RIGHT, padx=25, pady=18)

        main_box = tk.Frame(self, bg="white", bd=0, highlightbackground="#E2E8F0", highlightthickness=1)
        main_box.pack(fill=tk.BOTH, expand=True, padx=40, pady=40)

        lbl_indicacion = tk.Label(main_box, text="¿Cómo te sientes en este ciclo académico? Envía tu situación aquí:",
                                  fg=controller.azul_epn, bg="white", font=("Segoe UI", 14, "bold"))
        lbl_indicacion.pack(anchor=tk.W, padx=30, pady=(30, 5))

        lbl_nota_privacidad = tk.Label(main_box,
                                       text="Tu mensaje será analizado mediante algoritmos de Pattern Matching de bajo nivel con fines de apoyo preventivo.",
                                       fg=controller.texto_mutado, bg="white", font=("Segoe UI", 9, "italic"))
        lbl_nota_privacidad.pack(anchor=tk.W, padx=30, pady=(0, 20))

        self.txt_mensaje = tk.Text(main_box, font=("Segoe UI", 11), bg="#F8FAFC", fg=controller.texto_oscuro,
                                   relief="flat", highlightbackground="#CBD5E1", highlightthickness=1, wrap=tk.WORD)
        self.txt_mensaje.pack(fill=tk.BOTH, expand=True, padx=30, pady=10)
        self.txt_mensaje.insert(tk.END,
                                "Profesor, buenas tardes, me siento muy abrumado en este cuarto semestre. La carga de algoritmos es inmensa y me da miedo perder el semestre.")

        btn_enviar = tk.Button(main_box, text="🚀 Enviar Mensaje a Tutoría Institucional", bg=controller.azul_epn,
                               fg="white", font=("Segoe UI", 11, "bold"), activebackground=controller.dorado_epn,
                               activeforeground=controller.azul_epn, bd=0, cursor="hand2",
                               command=self.procesar_mensaje_estudiante)
        btn_enviar.pack(side=tk.BOTTOM, anchor=tk.E, padx=30, pady=25, ipady=8, ipadx=15)

    def al_mostrar_pantalla(self):
        if self.controller.usuario_actual:
            self.lbl_saludo.config(
                text=f"Bienvenido/a, {self.controller.usuario_actual.nombre_completo} — Portal de Acompañamiento EPN")

    def ejecutar_logout(self):
        self.controller.usuario_actual = None
        self.controller.mostrar_pantalla("PantallaLogin")

    def procesar_mensaje_estudiante(self):
        texto = self.txt_mensaje.get("1.0", tk.END).strip()
        if not texto:
            messagebox.showwarning("Validación del Sistema", "No se puede procesar una cadena o mensaje vacío.")
            return

        patron_por_defecto = "perder el semestre"
        reporte = ejecutar_benchmark(texto, patron_por_defecto)

        self.controller.tiempos_acumulados["KMP"].append(reporte["tiempos"]["kmp_us"])
        self.controller.tiempos_acumulados["Boyer-Moore"].append(reporte["tiempos"]["boyer_moore_us"])

        if reporte["resultado"]["detectado"]:
            self.controller.datos_alertas.append({
                "mensaje": texto,
                "patron": reporte["patron"],
                "categoria": "Riesgo académico crónico",
                "alerta": "Alto",
                "sugerencia": "Activar protocolo preventivo. Derivar a consejería estudiantil de la facultad."
            })

        messagebox.showinfo("Buzón Estudiantil EPN",
                            f"¡Mensaje de {self.controller.usuario_actual.nombre_completo} enviado!\n\nProcesado de manera exitosa mediante hilos de benchmarking.")
        self.txt_mensaje.delete("1.0", tk.END)


# ==================================================================
# VISTA 3: DASHBOARD DEL COORDINADOR DE BIENESTAR
# ==================================================================
class DashboardCoordinador(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#F4F6F9")
        self.controller = controller

        self.header = tk.Frame(self, bg=controller.azul_epn, height=70)
        self.header.pack(fill=tk.X, side=tk.TOP)
        self.header.pack_propagate(False)

        linea_decorativa = tk.Frame(self.header, bg=controller.dorado_epn, height=4)
        linea_decorativa.pack(fill=tk.X, side=tk.TOP)

        self.lbl_titulo = tk.Label(self.header, text="DASHBOARD DE BIENESTAR ESTUDIANTIL — EPN", fg="white",
                                   bg=controller.azul_epn, font=("Segoe UI", 14, "bold"))
        self.lbl_titulo.pack(side=tk.LEFT, padx=25, pady=(15, 10))

        btn_logout = tk.Button(self.header, text="🚪 Salir del Dashboard", bg="#2D3748", fg="white", bd=0,
                               font=("Segoe UI", 9, "bold"), cursor="hand2", padx=15, pady=5,
                               command=self.ejecutar_logout)
        btn_logout.pack(side=tk.RIGHT, padx=25, pady=(18, 10))

        main_container = tk.Frame(self, bg="#F4F6F9")
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        left_card = tk.Frame(main_container, bg="white", bd=0, highlightbackground="#E2E8F0", highlightthickness=1)
        left_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        lbl_card_left = tk.Label(left_card, text="Alertas Críticas Detectadas en Mensajes", fg=controller.azul_epn,
                                 bg="white", font=("Segoe UI", 12, "bold"))
        lbl_card_left.pack(anchor=tk.W, padx=15, pady=(15, 5))

        self.crear_tabla_alertas(left_card)

        self.right_card = tk.Frame(main_container, bg="white", bd=0, highlightbackground="#E2E8F0",
                                   highlightthickness=1, width=460)
        self.right_card.pack(side=tk.RIGHT, fill=tk.BOTH, expand=False, padx=(10, 0))
        self.right_card.pack_propagate(False)

        lbl_card_right = tk.Label(self.right_card, text="Analítica Visual e Impacto Algorítmico",
                                  fg=controller.azul_epn, bg="white", font=("Segoe UI", 12, "bold"))
        lbl_card_right.pack(anchor=tk.W, padx=15, pady=(15, 5))

        self.charts_frame = tk.Frame(self.right_card, bg="white")
        self.charts_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    def al_mostrar_pantalla(self):
        if self.controller.usuario_actual:
            self.lbl_titulo.config(
                text=f"PANEL DE ADMINISTRACIÓN — {self.controller.usuario_actual.nombre_completo.upper()}")
        self.recargar_filas_tabla()
        self.actualizar_graficos()

    def ejecutar_logout(self):
        self.controller.usuario_actual = None
        self.controller.mostrar_pantalla("PantallaLogin")

    def crear_tabla_alertas(self, contenedor):
        tabla_frame = tk.Frame(contenedor, bg="white")
        tabla_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        columnas = ("mensaje", "patron", "categoria", "alerta", "sugerencia")
        self.tabla = ttk.Treeview(tabla_frame, columns=columnas, show="headings")

        self.tabla.heading("mensaje", text="Mensaje Analizado")
        self.tabla.heading("patron", text="Patrón")
        self.tabla.heading("categoria", text="Categoría")
        self.tabla.heading("alerta", text="Riesgo")
        self.tabla.heading("sugerencia", text="Sugerencia de Acción")

        self.tabla.column("mensaje", width=240, anchor=tk.W)
        self.tabla.column("patron", width=90, anchor=tk.CENTER)
        self.tabla.column("categoria", width=120, anchor=tk.CENTER)
        self.tabla.column("alerta", width=65, anchor=tk.CENTER)
        self.tabla.column("sugerencia", width=240, anchor=tk.W)

        scrollbar = ttk.Scrollbar(tabla_frame, orient=tk.VERTICAL, command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scrollbar.set)

        self.tabla.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def recargar_filas_tabla(self):
        for item in self.tabla.get_children():
            self.tabla.delete(item)

        for idx, alerta in enumerate(self.controller.datos_alertas):
            tag = "par" if idx % 2 == 0 else "impar"
            self.tabla.insert("", tk.END, values=(
                alerta["mensaje"],
                alerta["patron"],
                alerta["categoria"],
                alerta["alerta"],
                alerta["sugerencia"]
            ), tags=(tag,))

        self.tabla.tag_configure("par", background="#FFFFFF")
        self.tabla.tag_configure("impar", background="#F8FAFC")

    def actualizar_graficos(self):
        for widget in self.charts_frame.winfo_children():
            widget.destroy()

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(4.8, 6.0))
        fig.patch.set_facecolor('white')

        conteo = {"Alto": 0, "Medio": 0}
        for item in self.controller.datos_alertas:
            nivel = item["alerta"]
            if nivel in conteo:
                conteo[nivel] += 1

        labels = list(conteo.keys())
        sizes = list(conteo.values())
        colores_pie = [self.controller.azul_epn, self.controller.dorado_epn]

        wedges, texts, autotexts = ax1.pie(
            sizes, labels=labels, autopct='%1.1f%%', startangle=140,
            colors=colores_pie, pctdistance=0.75,
            textprops=dict(color=self.controller.texto_oscuro, fontsize=9, weight="bold")
        )
        plt.setp(autotexts, size=9, weight="bold", color="white")
        centre_circle = plt.Circle((0, 0), 0.50, fc='white')
        ax1.add_artist(centre_circle)
        ax1.set_title("Nivel de Gravedad de Alertas Críticas", fontsize=11, color=self.controller.azul_epn,
                      weight='bold', pad=10)

        avg_kmp = sum(self.controller.tiempos_acumulados["KMP"]) / len(self.controller.tiempos_acumulados["KMP"])
        avg_bm = sum(self.controller.tiempos_acumulados["Boyer-Moore"]) / len(
            self.controller.tiempos_acumulados["Boyer-Moore"])

        algoritmos = ['KMP (Tu Core)', 'Boyer-Moore']
        tiempos = [avg_kmp, avg_bm]

        bars = ax2.bar(algoritmos, tiempos, color=[self.controller.azul_epn, self.controller.dorado_epn], width=0.35,
                       edgecolor="#CBD5E1", linewidth=0.5)
        ax2.set_ylabel('Tiempo CPU Promedio (µs)', fontsize=9, color=self.controller.texto_oscuro, weight="bold")
        ax2.set_title('Métricas de Eficiencia: KMP vs Boyer-Moore', fontsize=11, color=self.controller.azul_epn,
                      weight='bold', pad=10)

        ax2.grid(axis=str('y'), linestyle='--', alpha=0.5)
        ax2.spines['top'].set_visible(False)
        ax2.spines['right'].set_visible(False)
        ax2.tick_params(axis='both', labelsize=9)

        for bar in bars:
            height = bar.get_height()
            ax2.annotate(f'{height:.2f} µs',
                         xy=(bar.get_x() + bar.get_width() / 2, height),
                         xytext=(0, 4),
                         textcoords="offset points",
                         ha='center', va='bottom', fontsize=9, weight='bold', color=self.controller.texto_oscuro)

        plt.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.charts_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)


if __name__ == "__main__":
    app = SistemaBienestarApp()
    app.mainloop()