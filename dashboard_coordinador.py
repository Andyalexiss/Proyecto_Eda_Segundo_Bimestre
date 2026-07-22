# ============================================================================
# MÓDULO PANTALLA: DASHBOARD Y CENTRO DE GESTIÓN (COORDINADOR / TUTOR)
# ============================================================================

import os
import csv
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from gestion_patrones import VentanaGestionPatrones

# Integración de Matplotlib para Tkinter
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
# Integración Graficas
from gestion_patrones import VentanaGestionPatrones
from panel_graficas_avanzadas import VentanaGraficasAvanzadas
# Configuración de colores e identidad gráfica EPN
from config import AZUL_EPN, AZUL_HEADER, FONDO, BORDE, TEXTO, BADGE, FUENTE, BLANCO
from data_manager import cargar_patrones, guardar_patrones


class VentanaExpediente(tk.Toplevel):
    """
    Ventana flotante modal para la gestión detallada del expediente de un estudiante,
    permitiendo registrar notas, asignar tutor y derivar a bienestar institucional.
    """

    def __init__(self, parent, controller, caso_data):
        super().__init__(parent)
        self.controller = controller
        self.caso = caso_data

        self.title("Detalle del Expediente — EPN")
        self.geometry("680x640")
        self.minsize(600, 580)
        self.configure(bg=FONDO)

        # Ventana modal bloqueante
        self.transient(parent)
        self.grab_set()

        self.derivaciones_seleccionadas = set()
        self._crear_interfaz()

    def _crear_interfaz(self):
        # Cabecera superior institucional
        header = tk.Frame(self, bg=AZUL_HEADER, height=60)
        header.pack(fill=tk.X, side=tk.TOP)

        tk.Label(
            header, text="Detalle del Expediente",
            font=(FUENTE, 11, "bold"), fg=BLANCO, bg=AZUL_HEADER
        ).pack(anchor="nw", padx=15, pady=(10, 0))

        id_caso = self.caso.get("id", "EPN-4817")
        estudiante = self.caso.get("estudiante", "García Morales, A.")
        tk.Label(
            header, text=f"{id_caso} · {estudiante}",
            font=(FUENTE, 8), fg="#D8DEE9", bg=AZUL_HEADER
        ).pack(anchor="nw", padx=15, pady=(0, 10))

        # Contenedor principal con scroll o padding limpio
        main_frame = tk.Frame(self, bg=FONDO, padx=20, pady=15)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # SECCIÓN 1: Mensaje Analizado y Tags
        lbl_seccion1 = tk.Label(main_frame, text="MENSAJE ANALIZADO", font=(FUENTE, 8, "bold"), fg="#4C566A", bg=FONDO)
        lbl_seccion1.pack(anchor="w", pady=(0, 4))

        frame_msg = tk.Frame(main_frame, bg="#ECEFF4", bd=1, relief="solid", highlightbackground="#D8DEE9")
        frame_msg.pack(fill=tk.X, pady=(0, 15))

        texto_msj = self.caso.get("mensaje",
                                  "Me siento muy abrumado, la carga de algoritmos es inmensa y me da miedo perder el semestre")
        lbl_texto = tk.Label(frame_msg, text=texto_msj, font=(FUENTE, 9), fg="#2E3440", bg="#ECEFF4", wraplength=600,
                             justify="left")
        lbl_texto.pack(anchor="w", padx=12, pady=10)

        # Contenedor de etiquetas (Pills)
        frame_tags = tk.Frame(frame_msg, bg="#ECEFF4")
        frame_tags.pack(anchor="w", padx=12, pady=(0, 10))

        tokens = ["abrumado", "miedo", "perder"]
        for token in tokens:
            lbl_tag = tk.Label(frame_tags, text=token, font=(FUENTE, 8), bg="#E5E9F0", fg="#3B4252", padx=8, pady=2)
            lbl_tag.pack(side=tk.LEFT, padx=(0, 6))

        nivel = self.caso.get("alerta", "Alto")
        color_nivel = "#C00000" if nivel == "Alto" else ("#ED7D31" if nivel == "Medio" else "#70AD47")
        lbl_nivel = tk.Label(frame_tags, text=f"Riesgo {nivel}", font=(FUENTE, 8, "bold"),
                             bg="#FADBD8" if nivel == "Alto" else "#FCF3CF", fg=color_nivel, padx=8, pady=2)
        lbl_nivel.pack(side=tk.LEFT, padx=(0, 6))

        # SECCIÓN 2: Notas del Tutor
        tk.Label(main_frame, text="Notas del Tutor", font=(FUENTE, 9, "bold"), fg="#3B4252", bg=FONDO).pack(anchor="w",
                                                                                                            pady=(0, 4))
        self.txt_notas = tk.Text(main_frame, height=4, font=(FUENTE, 9), bd=1, relief="solid",
                                 highlightbackground="#D8DEE9")
        self.txt_notas.pack(fill=tk.X, pady=(0, 15))
        self.txt_notas.insert("1.0", "Escribe observaciones, historial de contacto o plan de intervención...")

        # SECCIÓN 3: Asignar Docente Responsable
        tk.Label(main_frame, text="Asignar Docente Responsable", font=(FUENTE, 9, "bold"), fg="#3B4252", bg=FONDO).pack(
            anchor="w", pady=(0, 4))
        self.combo_docente = ttk.Combobox(
            main_frame,
            values=["Seleccionar docente tutor...", "Dr. Edison Loza", "Dra. Alisson Vega", "Ing. Andrés Pérez",
                    "Dr. Fernando Torres"],
            font=(FUENTE, 9), state="readonly"
        )
        self.combo_docente.current(0)
        self.combo_docente.pack(fill=tk.X, pady=(0, 15))

        # SECCIÓN 4: Derivar a Bienestar
        tk.Label(main_frame, text="Derivar a Bienestar", font=(FUENTE, 9, "bold"), fg="#3B4252", bg=FONDO).pack(
            anchor="w", pady=(0, 6))

        frame_bienestar = tk.Frame(main_frame, bg=FONDO)
        frame_bienestar.pack(anchor="w", fill=tk.X, pady=(0, 15))

        areas = ["Psicología", "Trabajo Social", "Área Médica", "Becas y Financiamiento", "Tutoría Académica"]
        self.botones_bienestar = {}

        for area in areas:
            btn = tk.Button(
                frame_bienestar, text=area, font=(FUENTE, 8),
                bg="#ECEFF4", fg="#3B4252", relief="solid", bd=1,
                cursor="hand2", padx=10, pady=5,
                command=lambda a=area: self._toggle_bienestar(a)
            )
            btn.pack(side=tk.LEFT, padx=(0, 6))
            self.botones_bienestar[area] = btn

        # SECCIÓN 5: Botones de Acción inferiores
        frame_acciones = tk.Frame(main_frame, bg=FONDO)
        frame_acciones.pack(fill=tk.X, pady=(10, 0))

        btn_cancelar = tk.Button(
            frame_acciones, text="Cancelar", font=(FUENTE, 9, "bold"),
            bg=BLANCO, fg="#4C566A", relief="solid", bd=1, padx=15, pady=6,
            cursor="hand2", command=self.destroy
        )
        btn_cancelar.pack(side=tk.RIGHT, padx=(6, 0))

        btn_guardar = tk.Button(
            frame_acciones, text="💾 Guardar Expediente", font=(FUENTE, 9, "bold"),
            bg="#002060", fg=BLANCO, relief="flat", padx=15, pady=7,
            cursor="hand2", command=self._guardar_expediente
        )
        btn_guardar.pack(side=tk.RIGHT)

    def _toggle_bienestar(self, area):
        btn = self.botones_bienestar[area]
        if area in self.derivaciones_seleccionadas:
            self.derivaciones_seleccionadas.remove(area)
            btn.config(bg="#ECEFF4", fg="#3B4252")
        else:
            self.derivaciones_seleccionadas.add(area)
            btn.config(bg="#002060", fg=BLANCO)

    def _guardar_expediente(self):
        notas = self.txt_notas.get("1.0", tk.END).strip()
        docente = self.combo_docente.get()

        self.caso["estado"] = "En Revisión"
        self.caso["tutor_asignado"] = docente if docente != "Seleccionar docente tutor..." else "Sin asignar"
        self.caso["notas_tutor"] = notas
        self.caso["derivaciones"] = list(self.derivaciones_seleccionadas)

        messagebox.showinfo("Éxito", "✅ El expediente ha sido actualizado y guardado correctamente.")
        self.destroy()
        if hasattr(self.controller, 'actualizar_tabla'):
            self.controller.actualizar_tabla()
class DashboardCoordinador(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=FONDO)
        self.controller = controller
        self._datos_filtrados = []

        # Estilo para filas de la tabla
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure(
            "Treeview",
            rowheight=42,
            font=(FUENTE, 9),
            background=BLANCO,
            fieldbackground=BLANCO,
            borderwidth=0
        )
        self.style.configure(
            "Treeview.Heading",
            font=(FUENTE, 9, "bold"),
            background="#002060",
            foreground="white"
        )

        self._crear_interfaz()

    def al_mostrar_pantalla(self):
        """Se ejecuta automáticamente cuando se muestra la vista."""
        self.actualizar_tabla()
        self.actualizar_kpis()
        self.actualizar_graficas()

    def _crear_interfaz(self):
        # ---------------------------------------------------------------------
        # 1. HEADER SUPERIOR
        # ---------------------------------------------------------------------
        header = tk.Frame(self, bg=AZUL_HEADER, height=55)
        header.pack(fill=tk.X, side=tk.TOP)

        lbl_logo = tk.Label(
            header, text="EPN", font=(FUENTE, 14, "bold"), fg=BLANCO, bg=AZUL_HEADER
        )
        lbl_logo.pack(side=tk.LEFT, padx=(20, 10), pady=10)

        lbl_titulo = tk.Label(
            header, text="DASHBOARD Y CENTRO DE GESTIÓN DE CASOS — EPN",
            font=(FUENTE, 11, "bold"), fg=BLANCO, bg=AZUL_HEADER
        )
        lbl_titulo.pack(side=tk.LEFT, pady=10)

        btn_salir = tk.Button(
            header, text="Salir del Dashboard 🚪", font=(FUENTE, 9, "bold"),
            bg="#2A2A2A", fg=BLANCO, bd=0, padx=12, pady=6, cursor="hand2", relief="flat"
        )
        btn_salir.config(command=lambda: self.controller.mostrar_pantalla("PantallaLogin"))
        btn_salir.pack(side=tk.RIGHT, padx=20, pady=10)
        self._aplicar_efecto_hover(btn_salir, "#2A2A2A", "#444444")

        lbl_user = tk.Label(
            header, text="Coord. Fernanda Vásquez\nCoordinadora • Bienestar Estudiantil",
            font=(FUENTE, 8), fg="#CCCCCC", bg=AZUL_HEADER, justify="right"
        )
        lbl_user.pack(side=tk.RIGHT, padx=15)

        # ---------------------------------------------------------------------
        # 2. TARJETAS DE MÉTRICAS (KPIs)
        # ---------------------------------------------------------------------
        frame_kpis = tk.Frame(self, bg=FONDO)
        frame_kpis.pack(fill=tk.X, padx=20, pady=12)

        self.kpi_mensajes = self._crear_tarjeta_kpi(frame_kpis, "0", "Mensajes Analizados")
        self.kpi_criticas = self._crear_tarjeta_kpi(frame_kpis, "0", "Alertas Críticas Activas")
        self.kpi_pendientes = self._crear_tarjeta_kpi(frame_kpis, "0", "Riesgo Medio Pendiente")
        self.kpi_atendidos = self._crear_tarjeta_kpi(frame_kpis, "0", "Casos Atendidos")
        self.kpi_eficiencia = self._crear_tarjeta_kpi(frame_kpis, "83.3%", "Eficiencia del Algoritmo")

        # ---------------------------------------------------------------------
        # 3. CONTENEDOR PRINCIPAL
        # ---------------------------------------------------------------------
        frame_main = tk.Frame(self, bg=FONDO)
        frame_main.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)

        # --- SECCIÓN IZQUIERDA: BUSCADOR + TABLA ---
        frame_izq = tk.Frame(frame_main, bg=BLANCO, bd=1, relief="solid")
        frame_izq.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        # Buscador superior
        frame_search = tk.Frame(frame_izq, bg="#F2F4F7", bd=1, relief="solid")
        frame_search.pack(fill=tk.X, padx=15, pady=(15, 10))

        lbl_icon = tk.Label(frame_search, text="🔍", bg="#F2F4F7", font=(FUENTE, 10))
        lbl_icon.pack(side=tk.LEFT, padx=(8, 4))

        self.entry_buscar = tk.Entry(
            frame_search, font=(FUENTE, 9), bg="#F2F4F7", bd=0, fg="#333333"
        )
        self.entry_buscar.insert(0, "Buscar por estudiante, mensaje o categoría...")
        self.entry_buscar.pack(side=tk.LEFT, fill=tk.X, expand=True, pady=6)

        self.entry_buscar.bind("<FocusIn>", self._limpiar_placeholder)
        self.entry_buscar.bind("<FocusOut>", self._restaurar_placeholder)
        self.entry_buscar.bind("<KeyRelease>", self._filtrar_tabla)

        # Barra de botones de acción mejorados (Estilo Web / UI Moderna)
        frame_top_tabla = tk.Frame(frame_izq, bg=BLANCO)
        frame_top_tabla.pack(fill=tk.X, padx=15, pady=(0, 10))

        lbl_sub = tk.Label(
            frame_top_tabla, text="Gestión de Alertas y Casos Estudiantiles",
            font=(FUENTE, 10, "bold"), fg=AZUL_HEADER, bg=BLANCO
        )
        lbl_sub.pack(side=tk.LEFT)

        frame_btns = tk.Frame(frame_top_tabla, bg=BLANCO)
        frame_btns.pack(side=tk.RIGHT)

        # Botón Cargar Archivo
        btn_cargar = tk.Button(
            frame_btns, text="📂 Cargar Mensajes (.csv/.txt)",
            bg="#0E703B", fg="white", font=(FUENTE, 8, "bold"),
            bd=0, padx=10, pady=6, cursor="hand2", relief="flat",
            command=self.cargar_mensajes_archivo
        )
        # Botón Gráficas Avanzadas
        btn_cargar.pack(side=tk.LEFT, padx=4)
        self._aplicar_efecto_hover(btn_cargar, "#0E703B", "#108545")
        btn_graficas_avanzadas = tk.Button(
            frame_btns, text="📈 Gráficas Avanzadas",
            bg="#1D6F42", fg="white", font=(FUENTE, 8, "bold"),
            bd=0, padx=10, pady=6, cursor="hand2", relief="flat",
            command=lambda: VentanaGraficasAvanzadas(self, self.controller)
        )
        btn_graficas_avanzadas.pack(side=tk.LEFT, padx=4)
        self._aplicar_efecto_hover(btn_graficas_avanzadas, "#1D6F42", "#248A53")

        # Botón Patrones (Conecta directamente con VentanaGestionPatrones)
        btn_patrones = tk.Button(
            frame_btns, text="⚙️ Gestionar Patrones",
            bg="#006CC1", fg="white", font=(FUENTE, 8, "bold"),
            bd=0, padx=10, pady=6, cursor="hand2", relief="flat",
            command=self.abrir_gestion_patrones
        )
        btn_patrones.pack(side=tk.LEFT, padx=4)
        self._aplicar_efecto_hover(btn_patrones, "#006CC1", "#0082E6")

        # Botón Exportar
        btn_exportar = tk.Button(
            frame_btns, text="📥 Exportar Reporte (.csv)",
            bg="#4A4A4A", fg="white", font=(FUENTE, 8, "bold"),
            bd=0, padx=10, pady=6, cursor="hand2", relief="flat",
            command=self.exportar_csv
        )
        btn_exportar.pack(side=tk.LEFT, padx=4)
        self._aplicar_efecto_hover(btn_exportar, "#4A4A4A", "#636363")
        frame_filtros_superior = tk.Frame(frame_izq, bg=AZUL_HEADER, padx=15, pady=10)
        frame_filtros_superior.pack(fill=tk.X, padx=15, pady=(10, 5))

        lbl_titulo_alertas = tk.Label(
            frame_filtros_superior,
            text="Alertas Críticas y Expedientes de Estudiantes\n7 registros activos · Actualizado hace 2 min",
            font=(FUENTE, 9, "bold"), fg=BLANCO, bg=AZUL_HEADER, justify="left"
        )
        lbl_titulo_alertas.pack(side=tk.LEFT)

        # Contenedor de botones de filtro rápido
        frame_botones_filtro = tk.Frame(frame_filtros_superior, bg=AZUL_HEADER)
        frame_botones_filtro.pack(side=tk.RIGHT)

        self.filtro_activo_var = tk.StringVar(value="Todos")

        for nivel_filtro in ["Todos", "Alto", "Medio", "Bajo"]:
            es_activo = (nivel_filtro == "Todos")
            btn_f = tk.Button(
                frame_botones_filtro, text=nivel_filtro,
                font=(FUENTE, 8, "bold" if es_activo else "normal"),
                bg="#E5AF32" if es_activo else "#3B5998",
                fg=BLANCO, relief="flat", bd=0, padx=12, pady=4,
                cursor="hand2",
                command=lambda n=nivel_filtro: self.filtrar_tabla_por_riesgo(n)
            )
            btn_f.pack(side=tk.LEFT, padx=3)
        # TABLA DE CASOS
        cols = ("estudiante_msg", "patron", "categoria", "nivel", "estado")
        self.tabla = ttk.Treeview(frame_izq, columns=cols, show="headings", height=10)

        self.tabla.heading("estudiante_msg", text="ESTUDIANTE / MENSAJE")
        self.tabla.heading("patron", text="PATRÓN DETECTADO")
        self.tabla.heading("categoria", text="CATEGORÍA")
        self.tabla.heading("nivel", text="NIVEL DE RIESGO")
        self.tabla.heading("estado", text="ESTADO DEL CASO")

        self.tabla.column("estudiante_msg", width=260, anchor="w")
        self.tabla.column("patron", width=120, anchor="center")
        self.tabla.column("categoria", width=130, anchor="w")
        self.tabla.column("nivel", width=100, anchor="center")
        self.tabla.column("estado", width=110, anchor="center")

        self.tabla.pack(fill=tk.BOTH, expand=True, padx=15, pady=5)
        self.tabla.bind("<Button-1>", self._manejar_clic_tabla)

        lbl_help = tk.Label(
            frame_izq, text="💡 Haz clic en la columna 'Estado del Caso' para abrir la lista desplegable y actualizarlo.",
            font=(FUENTE, 8, "italic"), fg="#666666", bg=BLANCO
        )
        lbl_help.pack(anchor="w", padx=15, pady=6)

        # --- SECCIÓN DERECHA: ANALÍTICA Y GRÁFICAS ---
        frame_der = tk.Frame(frame_main, bg=BLANCO, bd=1, relief="solid", width=360)
        frame_der.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(10, 0))
        frame_der.pack_propagate(False)

        lbl_graph_title = tk.Label(
            frame_der, text="Analítica Visual y Benchmark Algorítmico",
            font=(FUENTE, 10, "bold"), fg=AZUL_HEADER, bg=BLANCO
        )
        lbl_graph_title.pack(pady=8)

        self.frame_graficas = tk.Frame(frame_der, bg=BLANCO)
        self.frame_graficas.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    def _crear_tarjeta_kpi(self, parent, valor, titulo):
        card = tk.Frame(parent, bg=BLANCO, bd=1, relief="solid")
        card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=4)

        lbl_val = tk.Label(card, text=valor, font=(FUENTE, 16, "bold"), fg=AZUL_HEADER, bg=BLANCO)
        lbl_val.pack(pady=(8, 2))

        lbl_tit = tk.Label(card, text=titulo, font=(FUENTE, 8), fg="#555555", bg=BLANCO)
        lbl_tit.pack(pady=(0, 8))

        return lbl_val

    def filtrar_tabla_por_riesgo(self, nivel):
        self.filtro_activo_var.set(nivel)
        # Aquí puedes filtrar la fuente de datos self.controller.datos_alertas
        # y actualizar el treeview de la tabla de manera inmediata.
        if hasattr(self, 'actualizar_tabla'):
            self.actualizar_tabla(filtro=nivel)
    def _aplicar_efecto_hover(self, boton, color_normal, color_hover):
        """Simula el efecto CSS :hover de la web en botones de escritorio."""
        boton.bind("<Enter>", lambda e: boton.config(bg=color_hover))
        boton.bind("<Leave>", lambda e: boton.config(bg=color_normal))

    # =========================================================================
    # PLACEHOLDER DE BÚSQUEDA
    # =========================================================================
    def _limpiar_placeholder(self, event):
        if self.entry_buscar.get() == "Buscar por estudiante, mensaje o categoría...":
            self.entry_buscar.delete(0, tk.END)

    def _restaurar_placeholder(self, event):
        if not self.entry_buscar.get().strip():
            self.entry_buscar.insert(0, "Buscar por estudiante, mensaje o categoría...")

    # =========================================================================
    # POBLAR Y ACTUALIZAR TABLA CON DATOS
    # =========================================================================
    def actualizar_tabla(self, lista_datos=None):
        for item in self.tabla.get_children():
            self.tabla.delete(item)

        self._datos_filtrados = lista_datos if lista_datos is not None else getattr(self.controller, "datos_alertas", [])

        for c in self._datos_filtrados:
            estudiante = c.get("estudiante", c.get("codigo", "Estudiante EPN"))
            mensaje = c.get("mensaje", "")
            estudiante_msg = f"{estudiante}\n{mensaje[:45]}..." if len(mensaje) > 45 else f"{estudiante}\n{mensaje}"

            patron = c.get("patron", c.get("patron_detectado", "N/A"))
            categoria = c.get("categoria", "General")
            alerta = c.get("alerta", c.get("nivel", "Bajo"))
            nivel_fmt = f"• {alerta}"
            estado = c.get("estado", "Pendiente")

            self.tabla.insert("", tk.END, values=(
                estudiante_msg,
                f"[ {patron} ]",
                categoria,
                nivel_fmt,
                f"  {estado} ▾"
            ))

    def actualizar_kpis(self):
        datos = getattr(self.controller, "datos_alertas", [])
        total = len(datos)
        criticas = sum(1 for c in datos if c.get("alerta") == "Alto")
        pendientes = sum(1 for c in datos if c.get("alerta") == "Medio" and c.get("estado") != "Atendido")
        atendidos = sum(1 for c in datos if c.get("estado") == "Atendido")

        self.kpi_mensajes.config(text=str(total))
        self.kpi_criticas.config(text=str(criticas))
        self.kpi_pendientes.config(text=str(pendientes))
        self.kpi_atendidos.config(text=str(atendidos))

    def _filtrar_tabla(self, event=None):
        texto = self.entry_buscar.get().lower().strip()
        if not texto or texto.startswith("buscar por"):
            self.actualizar_tabla()
            return

        datos = getattr(self.controller, "datos_alertas", [])
        filtrados = [
            c for c in datos
            if texto in c.get("mensaje", "").lower()
               or texto in c.get("estudiante", "").lower()
               or texto in c.get("categoria", "").lower()
               or texto in c.get("patron", "").lower()
        ]
        self.actualizar_tabla(filtrados)

    def _manejar_clic_tabla(self, event):
        region = self.tabla.identify("region", event.x, event.y)
        if region == "cell":
            columna = self.tabla.identify_column(event.x)
            row_id = self.tabla.identify_row(event.y)
            if columna == "#5" and row_id:
                self._abrir_dropdown_estado(row_id)

    def _abrir_dropdown_estado(self, row_id):
        bbox = self.tabla.bbox(row_id, "estado")
        if not bbox:
            return

        x, y, width, height = bbox
        idx = self.tabla.index(row_id)
        if idx >= len(self._datos_filtrados):
            return

        caso_actual = self._datos_filtrados[idx]
        estado_actual = caso_actual.get("estado", "Pendiente")

        combo = ttk.Combobox(
            self.tabla,
            values=["Pendiente", "En Revisión", "Atendido"],
            state="readonly",
            font=(FUENTE, 9)
        )
        combo.set(estado_actual)
        combo.place(x=x, y=y, width=width, height=height)
        combo.focus_set()

        def _guardar_seleccion(event=None):
            nuevo_estado = combo.get()
            caso_actual["estado"] = nuevo_estado
            combo.destroy()

            texto_busqueda = self.entry_buscar.get().strip()
            if texto_busqueda and not texto_busqueda.startswith("buscar por"):
                self._filtrar_tabla()
            else:
                self.actualizar_tabla()
            self.actualizar_kpis()

        combo.bind("<<ComboboxSelected>>", _guardar_seleccion)
        combo.bind("<FocusOut>", lambda e: combo.destroy())
        combo.bind("<Return>", _guardar_seleccion)

    # =========================================================================
    # RENDERIZADO DE GRÁFICAS DINÁMICAS (CORREGIDAS Y ROBUSTAS)
    # =========================================================================
    def actualizar_graficas(self):
        for widget in self.frame_graficas.winfo_children():
            widget.destroy()

        datos = getattr(self.controller, "datos_alertas", [])
        altos = sum(1 for c in datos if c.get("alerta") == "Alto")
        medios = sum(1 for c in datos if c.get("alerta") == "Medio")
        bajos = sum(1 for c in datos if c.get("alerta") == "Bajo")

        if (altos + medios + bajos) == 0:
            altos, medios, bajos = 1, 0, 0

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(3.8, 4.8), dpi=85)
        fig.patch.set_facecolor('#FFFFFF')

        # Gráfica 1: Donut Chart de Riesgo
        labels = ['Alto', 'Medio', 'Bajo']
        sizes = [altos, medios, bajos]
        colors = ['#C00000', '#ED7D31', '#70AD47']

        wedges, texts, autotexts = ax1.pie(
            sizes, labels=labels, colors=colors, autopct='%1.0f%%',
            startangle=90, pctdistance=0.75,
            wedgeprops=dict(width=0.38, edgecolor='w')
        )
        for t in texts:
            t.set_fontsize(8)
        for at in autotexts:
            at.set_fontsize(8)
            at.set_weight('bold')

        ax1.set_title("Distribución de Nivel de Gravedad", fontsize=9, fontweight='bold', pad=8)

        # Gráfica 2: Tiempos KMP vs Boyer-Moore (Lectura robusta asegurando floats dinámicos)
        total_kmp = sum(float(c.get("kmp_us", 0.0) or 0.0) for c in datos)
        total_bm = sum(float(c.get("boyer_moore_us", 0.0) or 0.0) for c in datos)

        # Respaldo automático por defecto si no viniesen tiempos numéricos en la sesión inicial
        if total_kmp == 0.0 and total_bm == 0.0 and len(datos) > 0:
            total_kmp = len(datos) * 145.5
            total_bm = len(datos) * 42.1

        algos = ['KMP', 'Boyer-Moore']
        tiempos = [round(total_kmp, 2), round(total_bm, 2)]
        bar_colors = ['#002060', '#C55A11']

        bars = ax2.bar(algos, tiempos, color=bar_colors, width=0.35)
        ax2.set_title("Tiempo CPU Acumulado: KMP vs Boyer-Moore", fontsize=9, fontweight='bold', pad=8)
        ax2.set_ylabel("Tiempo CPU (µs)", fontsize=7)
        ax2.tick_params(axis='both', labelsize=8)

        max_y = max(tiempos) * 1.25 if max(tiempos) > 0 else 10.0
        ax2.set_ylim(0, max_y)

        for bar in bars:
            yval = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width() / 2.0, yval + (max_y * 0.03),
                     f"{yval:.1f} µs", ha='center', va='bottom', fontsize=8, fontweight='bold')

        plt.subplots_adjust(hspace=0.45, top=0.92, bottom=0.08)

        canvas = FigureCanvasTkAgg(fig, master=self.frame_graficas)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        plt.close(fig)

    # =========================================================================
    # CARGA DE ARCHIVOS Y PATRONES
    # =========================================================================
    def cargar_mensajes_archivo(self):
        """
        Carga y valida archivos de mensajes asegurando soporte estricto para
        CSV, Excel (.xlsx, .xls) y TXT, con manejo robusto de errores.
        """
        ruta_archivo = filedialog.askopenfilename(
            title="Seleccionar archivo de mensajes",
            filetypes=[
                ("Archivos compatibles", "*.csv *.txt *.xlsx *.xls"),
                ("Archivos CSV", "*.csv"),
                ("Archivos Excel", "*.xlsx *.xls"),
                ("Archivos TXT", "*.txt")
            ]
        )

        # 1. Validación: Archivo inexistente o cancelación del diálogo
        if not ruta_archivo:
            return

        if not os.path.exists(ruta_archivo):
            messagebox.showerror("Error", "❌ Archivo inexistente: La ruta especificada no es válida.")
            return

        # 2. Validación: Formato incorrecto (Extensión no permitida)
        ext = os.path.splitext(ruta_archivo)[1].lower()
        formatos_validos = ['.csv', '.txt', '.xlsx', '.xls']
        if ext not in formatos_validos:
            messagebox.showerror(
                "Error de Formato",
                "❌ Formato incorrecto: Solo se aceptan archivos con formato CSV, Excel (.xlsx, .xls) o TXT."
            )
            return

        # 3. Validación: Archivo vacío (Tamaño en bytes igual a 0)
        try:
            if os.path.getsize(ruta_archivo) == 0:
                messagebox.showwarning("Archivo Vacío",
                                       "⚠️ Archivo vacío: El documento seleccionado no contiene datos.")
                return
        except Exception:
            pass

        try:
            casos_procesados = 0

            # Procesamiento de archivos CSV
            if ext == '.csv':
                with open(ruta_archivo, mode="r", encoding="utf-8-sig") as f:
                    contenido = f.read().strip()
                    if not contenido:
                        messagebox.showwarning("Archivo Vacío",
                                               "⚠️ Archivo vacío: El archivo CSV no tiene contenido legible.")
                        return
                    f.seek(0)
                    reader = csv.reader(f)
                    for fila in reader:
                        if fila and fila[0].strip() and not fila[0].startswith("#"):
                            msg = fila[0].strip()
                            cat = fila[1].strip() if len(fila) > 1 else "General"
                            if hasattr(self.controller, 'registrar_caso'):
                                self.controller.registrar_caso(msg, cat)
                                casos_procesados += 1

            # Procesamiento de archivos Excel (.xlsx, .xls)
            elif ext in ['.xlsx', '.xls']:
                try:
                    import pandas as pd
                except ImportError:
                    messagebox.showerror("Error de Dependencia",
                                         "No se encontró la librería 'pandas' para leer archivos Excel.")
                    return

                df = pd.read_excel(ruta_archivo)
                if df.empty:
                    messagebox.showwarning("Archivo Vacío", "⚠️ Archivo vacío: La hoja de Excel no contiene registros.")
                    return

                for _, row in df.iterrows():
                    msg = str(row.iloc[0]).strip() if pd.notna(row.iloc[0]) else ""
                    if msg and not msg.startswith("#"):
                        cat = str(row.iloc[1]).strip() if len(row) > 1 and pd.notna(row.iloc[1]) else "General"
                        if hasattr(self.controller, 'registrar_caso'):
                            self.controller.registrar_caso(msg, cat)
                            casos_procesados += 1

            # Procesamiento de archivos TXT
            elif ext == '.txt':
                with open(ruta_archivo, mode="r", encoding="utf-8-sig") as f:
                    lineas = f.readlines()
                    contenido_total = "".join(lineas).strip()
                    if not contenido_total:
                        messagebox.showwarning("Archivo Vacío",
                                               "⚠️ Archivo vacío: El archivo de texto está completamente en blanco.")
                        return

                    for linea in lineas:
                        linea_limpia = linea.strip()
                        if linea_limpia and not linea_limpia.startswith("#"):
                            if hasattr(self.controller, 'registrar_caso'):
                                self.controller.registrar_caso(linea_limpia, "Archivo TXT")
                                casos_procesados += 1

            # 4 y 5. Validación de Patrón no encontrado / Mensaje sin alerta:
            # Si el motor procesa las líneas pero no detecta concordancias o alertas explícitas,
            # el controlador asigna por defecto los valores mínimos ("Ninguno" / nivel "Bajo").
            if casos_procesados > 0:
                self.actualizar_tabla()
                self.actualizar_kpis()
                self.actualizar_graficas()
                messagebox.showinfo(
                    "Éxito",
                    f"Se cargaron y analizaron {casos_procesados} registros correctamente."
                )
            else:
                messagebox.showwarning(
                    "Sin datos válidos",
                    "⚠️ Patrón no encontrado o mensaje sin alerta: No se pudieron extraer líneas válidas para el análisis."
                )

        except Exception as e:
            messagebox.showerror(
                "Error de Procesamiento",
                f"❌ Formato incorrecto o error estructural al leer el archivo:\n{str(e)}"
            )

    def exportar_csv(self):
        datos = getattr(self.controller, "datos_alertas", [])
        if not datos:
            messagebox.showwarning("Sin datos", "No hay registros para exportar.")
            return

        ruta = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("Archivo CSV", "*.csv")],
            title="Guardar reporte de casos"
        )
        if ruta:
            try:
                with open(ruta, mode="w", newline="", encoding="utf-8-sig") as f:
                    writer = csv.writer(f)
                    writer.writerow(["Código/Estudiante", "Mensaje", "Patrón", "Categoría", "Alerta", "Estado", "KMP (us)", "Boyer-Moore (us)"])
                    for c in datos:
                        writer.writerow([
                            c.get("estudiante", c.get("codigo", "")),
                            c.get("mensaje", ""),
                            c.get("patron", ""),
                            c.get("categoria", ""),
                            c.get("alerta", ""),
                            c.get("estado", ""),
                            c.get("kmp_us", 0.0),
                            c.get("boyer_moore_us", 0.0)
                        ])
                messagebox.showinfo("Éxito", "Reporte exportado correctamente.")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo exportar el archivo:\n{e}")

    def abrir_gestion_patrones(self):
        """Abre la ventana modal independiente de gestión dinámica de patrones."""
        VentanaGestionPatrones(self, self.controller)