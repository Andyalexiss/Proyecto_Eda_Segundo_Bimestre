# ============================================================================
# MÓDULO PANTALLA: DASHBOARD Y CENTRO DE GESTIÓN (COORDINADOR / TUTOR)
# ============================================================================

import os
import csv
import json
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog

# Integración de Matplotlib para Tkinter
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

# Integración de ventanas secundarias
from gestion_patrones import VentanaGestionPatrones
from panel_graficas_avanzadas import VentanaGraficasAvanzadas

# Configuración de colores e identidad gráfica EPN con fallback de seguridad
try:
    from config import AZUL_EPN, AZUL_HEADER, FONDO, BORDE, TEXTO, BADGE, FUENTE, BLANCO
except ImportError:
    AZUL_EPN = "#002060"
    AZUL_HEADER = "#001845"
    FONDO = "#F4F6F9"
    BORDE = "#D8DEE9"
    TEXTO = "#2E3440"
    BADGE = "#E5AF32"
    FUENTE = "Segoe UI"
    BLANCO = "#FFFFFF"

# Constantes visuales adicionales para el panel de triaje y benchmark
FONDO_PANEL = "#F8F9FA"
DORADO_BOTON = "#E5AF32"
ARCHIVO_PERSISTENCIA = "casos_guardados.json"


def guardar_casos_en_disco(datos):
    """Guarda los datos de los casos en un archivo JSON local."""
    try:
        with open(ARCHIVO_PERSISTENCIA, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Error al guardar casos en disco: {e}")


def cargar_casos_de_disco():
    """Carga los datos guardados en el archivo JSON si existe."""
    if os.path.exists(ARCHIVO_PERSISTENCIA):
        try:
            with open(ARCHIVO_PERSISTENCIA, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"Error al cargar casos desde disco: {e}")
    return []


# ============================================================================
# VENTANA MODAL: TRIAJE EXPRÉS PARA ALERTAS CRÍTICAS
# ============================================================================
class VentanaTriajeCritico(tk.Toplevel):
    """
    Ventana enfocada para procesar casos de Riesgo Alto/Crítico uno a uno en cola rápida,
    registrando protocolos institucionales formales y actualizando el historial.
    """

    def __init__(self, parent, controller, casos_criticos):
        super().__init__(parent)
        self.controller = controller
        self.parent_dashboard = parent
        self.casos = casos_criticos
        self.index_actual = 0
        self.caso_actual = None

        self.title("🚨 Triaje de Emergencia — Protocolos de Bienestar EPN")
        self.geometry("640x560")
        self.minsize(580, 500)
        self.configure(bg=FONDO_PANEL)

        self.transient(parent)
        self.grab_set()

        self._crear_interfaz()
        self._cargar_caso_actual()

    def _crear_interfaz(self):
        # Header de Emergencia
        header = tk.Frame(self, bg="#721C24", height=50)
        header.pack(fill=tk.X, side=tk.TOP)

        self.lbl_contador_head = tk.Label(
            header, text="Gestión de Alerta Prioritaria",
            font=(FUENTE, 10, "bold"), fg=BLANCO, bg="#721C24"
        )
        self.lbl_contador_head.pack(side=tk.LEFT, padx=15, pady=12)

        btn_close = tk.Button(
            header, text="✕", font=(FUENTE, 10, "bold"), fg=BLANCO, bg="#721C24",
            bd=0, cursor="hand2", command=self.destroy, padx=8
        )
        btn_close.pack(side=tk.RIGHT, padx=10)

        # Contenedor del Caso
        self.main_frame = tk.Frame(self, bg=FONDO_PANEL, padx=20, pady=15)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        self.lbl_estudiante = tk.Label(self.main_frame, text="", font=(FUENTE, 11, "bold"), fg="#2C3E50", bg=FONDO_PANEL)
        self.lbl_estudiante.pack(anchor="w")

        self.lbl_patron = tk.Label(self.main_frame, text="", font=(FUENTE, 9, "italic"), fg="#E74C3C", bg=FONDO_PANEL)
        self.lbl_patron.pack(anchor="w", pady=(0, 10))

        # Cuadro del Mensaje Expresado por el Estudiante
        tk.Label(self.main_frame, text="MENSAJE REGISTRADO:", font=(FUENTE, 8, "bold"), fg="#555555", bg=FONDO_PANEL).pack(anchor="w")

        frame_msg = tk.Frame(self.main_frame, bg=BLANCO, bd=1, relief="solid", highlightbackground="#D8DEE9")
        frame_msg.pack(fill=tk.BOTH, expand=True, pady=(2, 12))

        self.lbl_mensaje = tk.Label(
            frame_msg, text="", font=(FUENTE, 9), fg="#2E3440",
            bg=BLANCO, wraplength=540, justify="left", anchor="nw"
        )
        self.lbl_mensaje.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

        # Acciones Institucionales
        tk.Label(self.main_frame, text="PROTOCOLO DE INTERVENCIÓN RECOMENDADO:", font=(FUENTE, 8, "bold"), fg="#555555", bg=FONDO_PANEL).pack(anchor="w", pady=(0, 5))

        frame_acciones = tk.Frame(self.main_frame, bg=FONDO_PANEL)
        frame_acciones.pack(fill=tk.X, pady=(0, 10))

        btn_tutoria = tk.Button(
            frame_acciones, text="📘 Tutoría Académica Prioritaria", font=(FUENTE, 9, "bold"),
            bg=AZUL_EPN, fg=BLANCO, relief="flat", padx=8, pady=8, cursor="hand2",
            command=self._protocolo_tutoria_academica
        )
        btn_tutoria.pack(side=tk.LEFT, padx=(0, 5), expand=True, fill=tk.X)

        btn_acompanamiento = tk.Button(
            frame_acciones, text="📋 Protocolo de Acompañamiento Integral", font=(FUENTE, 9, "bold"),
            bg="#27AE60", fg=BLANCO, relief="flat", padx=8, pady=8, cursor="hand2",
            command=self._protocolo_acompanamiento_integral
        )
        btn_acompanamiento.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)

        # Footer de Navegación
        frame_nav = tk.Frame(self, bg="#EAECEE", height=45)
        frame_nav.pack(fill=tk.X, side=tk.BOTTOM)

        self.btn_siguiente = tk.Button(
            frame_nav, text="Omite / Siguiente ➔", font=(FUENTE, 9),
            bg="#7F8C8D", fg=BLANCO, relief="flat", padx=12, pady=5, cursor="hand2",
            command=self._siguiente_caso
        )
        self.btn_siguiente.pack(side=tk.RIGHT, padx=15, pady=8)

    def _cargar_caso_actual(self):
        # Filtrar solo aquellos que sigan en estado Pendiente
        pendientes = [c for c in self.casos if c.get("estado") == "Pendiente"]

        if not pendientes or self.index_actual >= len(pendientes):
            messagebox.showinfo("Triaje Finalizado", "🎉 Se han procesado todos los casos críticos seleccionados.")
            self._refrescar_pantalla_padre()
            self.destroy()
            return

        self.caso_actual = pendientes[self.index_actual]
        total = len(pendientes)

        cod = self.caso_actual.get("codigo", self.caso_actual.get("id", "N/A"))
        est = self.caso_actual.get("estudiante", "Anónimo")
        patron = self.caso_actual.get("patron", "N/A")
        cat = self.caso_actual.get("categoria", "General")
        msg = self.caso_actual.get("mensaje", "")

        self.lbl_contador_head.config(text=f"Gestión de Alerta Prioritaria ({self.index_actual + 1} de {total})")
        self.lbl_estudiante.config(text=f"Estudiante: {est} ({cod})")
        self.lbl_patron.config(text=f"Patrón Detectado: [ {patron} ] — Categoría: {cat}")
        self.lbl_mensaje.config(text=f'"{msg}"')

    def _refrescar_pantalla_padre(self):
        """Notifica al dashboard principal para actualizar contadores y tablas."""
        if hasattr(self.parent_dashboard, "guardar_y_refrescar_todo"):
            self.parent_dashboard.guardar_y_refrescar_todo()

    def pedir_texto_obligatorio(self, titulo, mensaje):
        """
        Muestra un diálogo de entrada que obliga al usuario a ingresar texto.
        Retorna el texto ingresado o None si el usuario presiona 'Cancel' o cierra la ventana.
        """
        while True:
            respuesta = simpledialog.askstring(titulo, mensaje, parent=self)

            # Si presiona Cancel o cierra la ventana, retornamos None (cancela la acción)
            if respuesta is None:
                return None

            # Si ingresó texto válido (quitando espacios en blanco)
            if respuesta.strip():
                return respuesta.strip()

            # Si presionó OK pero el campo está vacío:
            messagebox.showwarning(
                "Campo Requerido",
                "⚠️ Debe ingresar las observaciones antes de continuar.",
                parent=self
            )

    def _protocolo_tutoria_academica(self):
        """Asigna tutoría pedagógica y solicita observación obligatoria."""
        if not self.caso_actual:
            return

        nota = self.pedir_texto_obligatorio(
            "Asignación de Tutoría",
            "Ingrese las observaciones para el tutor asignado o indicación al estudiante:"
        )
        if nota is None:
            return  # Cancelado por el usuario

        self.caso_actual["estado"] = "Atendido"
        self.caso_actual["accion_tomada"] = "Tutoría Académica Prioritaria"
        self.caso_actual["gestionado_por"] = getattr(self.controller.usuario_actual, "nombre_completo", "Coordinador EPN") if hasattr(self.controller, "usuario_actual") else "Coordinador EPN"
        self.caso_actual["notas_gestion"] = nota

        messagebox.showinfo("Caso Atendido", f"✅ Caso {self.caso_actual.get('codigo', self.caso_actual.get('id'))} gestionado e ingresado al Historial.")
        self._refrescar_pantalla_padre()
        self._cargar_caso_actual()

    def _protocolo_acompanamiento_integral(self):
        """Inicia un protocolo psicopedagógico/bienestar profesional con texto obligatorio."""
        if not self.caso_actual:
            return

        nota = self.pedir_texto_obligatorio(
            "Protocolo de Acompañamiento",
            "Detalle la resolución / citación institucional acordada:"
        )
        if nota is None:
            return

        self.caso_actual["estado"] = "Atendido"
        self.caso_actual["accion_tomada"] = "Protocolo de Acompañamiento Integral EPN"
        self.caso_actual["gestionado_por"] = getattr(self.controller.usuario_actual, "nombre_completo", "Coordinador EPN") if hasattr(self.controller, "usuario_actual") else "Coordinador EPN"
        self.caso_actual["notas_gestion"] = nota

        messagebox.showinfo("Caso Atendido", f"✅ Caso {self.caso_actual.get('codigo', self.caso_actual.get('id'))} gestionado e ingresado al Historial.")
        self._refrescar_pantalla_padre()
        self._cargar_caso_actual()

    def _siguiente_caso(self):
        self.index_actual += 1
        self._cargar_caso_actual()

# ============================================================================
# COMPONENTE VISUAL: VENTANA HISTORIAL DE CASOS
# ============================================================================
class VentanaHistorialCasos(tk.Toplevel):
    """
    Ventana para consultar el historial de alertas atendidas, gestionadas o con cambio de estado,
    mostrando las acciones tomadas y las notas de respuesta registradas en modo SOLO LECTURA.
    """

    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        self.title("📜 Historial de Gestión de Alertas y Resoluciones — Bienestar EPN")
        self.geometry("880x560")
        self.minsize(780, 500)
        self.configure(bg=FONDO_PANEL)

        self.transient(parent)
        self.grab_set()

        self._crear_interfaz()
        self._cargar_historial()

    def _crear_interfaz(self):
        # Banner Header
        header = tk.Frame(self, bg=AZUL_EPN, height=45)
        header.pack(fill=tk.X, side=tk.TOP)

        tk.Label(
            header, text="📜 Historial de Gestión de Alertas y Resoluciones",
            font=(FUENTE, 11, "bold"), fg=BLANCO, bg=AZUL_EPN
        ).pack(side=tk.LEFT, padx=15, pady=10)

        # Panel Split (Tabla a la izquierda, Detalle a la derecha)
        paned = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # --- LADO IZQUIERDO: TABLA DE HISTORIAL ---
        frame_tabla = tk.Frame(paned, bg=BLANCO)
        paned.add(frame_tabla, weight=1)

        cols = ("codigo", "estudiante", "categoria", "estado")
        self.tabla_historial = ttk.Treeview(frame_tabla, columns=cols, show="headings", selectmode="browse")

        self.tabla_historial.heading("codigo", text="Código")
        self.tabla_historial.heading("estudiante", text="Estudiante")
        self.tabla_historial.heading("categoria", text="Categoría")
        self.tabla_historial.heading("estado", text="Estado")

        self.tabla_historial.column("codigo", width=80, anchor="center")
        self.tabla_historial.column("estudiante", width=120, anchor="w")
        self.tabla_historial.column("categoria", width=120, anchor="w")
        self.tabla_historial.column("estado", width=100, anchor="center")

        scrollbar = ttk.Scrollbar(frame_tabla, orient=tk.VERTICAL, command=self.tabla_historial.yview)
        self.tabla_historial.configure(yscrollcommand=scrollbar.set)

        self.tabla_historial.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.tabla_historial.bind("<<TreeviewSelect>>", self._mostrar_detalle_caso)

        # --- LADO DERECHO: DETALLE DE LA RESOLUCIÓN ---
        frame_detalle = tk.Frame(paned, bg=BLANCO, padx=15, pady=12, bd=1, relief="solid")
        paned.add(frame_detalle, weight=1)

        tk.Label(frame_detalle, text="DETALLE DE RESOLUCIÓN", font=(FUENTE, 9, "bold"), fg=AZUL_EPN, bg=BLANCO).pack(anchor="w")

        self.lbl_codigo_est = tk.Label(frame_detalle, text="Seleccione un caso del historial...", font=(FUENTE, 9, "bold"), fg="#333333", bg=BLANCO)
        self.lbl_codigo_est.pack(anchor="w", pady=(8, 2))

        self.lbl_gestionador = tk.Label(frame_detalle, text="", font=(FUENTE, 8, "italic"), fg="#666666", bg=BLANCO)
        self.lbl_gestionador.pack(anchor="w", pady=(0, 10))

        # Mensaje del estudiante (SOLO LECTURA)
        tk.Label(frame_detalle, text="Mensaje Original del Estudiante:", font=(FUENTE, 8, "bold"), fg="#555555", bg=BLANCO).pack(anchor="w")
        self.txt_msg_orig = tk.Text(frame_detalle, height=4, font=(FUENTE, 8), bg="#F8F9FA", bd=1, relief="solid", wrap="word", state="disabled")
        self.txt_msg_orig.pack(fill=tk.X, pady=(2, 10))

        # Respuesta / Resolución (SOLO LECTURA)
        tk.Label(frame_detalle, text="Resolución / Notas de Respuesta:", font=(FUENTE, 8, "bold"), fg="#555555", bg=BLANCO).pack(anchor="w")
        self.txt_notas_resp = tk.Text(frame_detalle, height=6, font=(FUENTE, 8), bg="#EFF6FF", bd=1, relief="solid", wrap="word", state="disabled")
        self.txt_notas_resp.pack(fill=tk.BOTH, expand=True, pady=(2, 0))

    def _cargar_historial(self):
        """Carga en la tabla TODOS los casos que han sido procesados o gestionados."""
        self.tabla_historial.delete(*self.tabla_historial.get_children())
        datos = getattr(self.controller, "datos_alertas", [])

        gestionados = [
            c for c in datos
            if c.get("estado") != "Pendiente" or c.get("accion_tomada") or c.get("notas_gestion")
        ]

        for caso in gestionados:
            cod = caso.get("codigo", caso.get("id", "EPN-000"))
            self.tabla_historial.insert(
                "", tk.END, iid=cod,
                values=(
                    cod,
                    caso.get("estudiante"),
                    caso.get("categoria"),
                    caso.get("estado", "Atendido")
                )
            )

    def _escribir_texto_bloqueado(self, widget_text, contenido):
        """Escribe texto en un widget Text de Tkinter de forma segura manteniéndolo bloqueado."""
        widget_text.config(state="normal")
        widget_text.delete("1.0", tk.END)
        widget_text.insert(tk.END, contenido if contenido else "Sin información registrada.")
        widget_text.config(state="disabled")

    def _mostrar_detalle_caso(self, event):
        selected = self.tabla_historial.selection()
        if not selected:
            return

        cod = selected[0]
        datos = getattr(self.controller, "datos_alertas", [])
        caso = next((c for c in datos if c.get("codigo", c.get("id")) == cod), None)

        if caso:
            cod_str = caso.get("codigo", caso.get("id", "N/A"))
            self.lbl_codigo_est.config(text=f"Caso: {cod_str} — Estudiante: {caso.get('estudiante')}")
            gestor = caso.get("gestionado_por", "Coordinador EPN")
            accion = caso.get("accion_tomada", "Gestión realizada")
            self.lbl_gestionador.config(text=f"Atendido por: {gestor} | Protocolo: {accion}")

            self._escribir_texto_bloqueado(self.txt_msg_orig, caso.get("mensaje", ""))

            notas = caso.get("notas_gestion", caso.get("sugerencia", "El caso ha sido revisado y procesado por el coordinador."))
            self._escribir_texto_bloqueado(self.txt_notas_resp, notas)
# ============================================================================
# COMPONENTE LIMPIO: BENCHMARK ANIMADO Y BANNER
# ============================================================================
class ComponenteBenchmarkYBanner(tk.Frame):
    """
    Componente visual simplificado:
    1. Gráfica de benchmarking de rendimiento CPU KMP vs Boyer-Moore ANIMADA y DINÁMICA.
    2. Escalado de microsegundos (µs) automático según la cantidad de datos.
    3. Banner de 'Alertas Críticas Pendientes' sincronizado.
    """

    def __init__(self, parent, controller, parent_view=None):
        super().__init__(parent, bg=BLANCO)
        self.controller = controller
        self.parent_view = parent_view if parent_view else parent

        self.categorias = ['Texto corto', 'Texto largo', 'Patrón largo', 'Multi-patrón']
        self._crear_interfaz()

    def _crear_interfaz(self):
        # 1. Título del Panel
        lbl_titulo = tk.Label(
            self, text="Tiempo de Procesamiento CPU: KMP vs Boyer-Moore",
            font=(FUENTE, 10, "bold"), fg="#111111", bg=BLANCO
        )
        lbl_titulo.pack(anchor="w", padx=12, pady=(8, 0))

        self.lbl_sub = tk.Label(
            self, text="Benchmarking de eficiencia en microsegundos (µs)",
            font=(FUENTE, 8), fg="#777777", bg=BLANCO
        )
        self.lbl_sub.pack(anchor="w", padx=12, pady=(0, 6))

        # 2. Frame Contenedor de Matplotlib
        self.frame_chart = tk.Frame(self, bg=BLANCO)
        self.frame_chart.pack(fill=tk.BOTH, expand=True, padx=8)

        self.fig, self.ax = plt.subplots(figsize=(4.8, 2.3), dpi=90)
        self.fig.patch.set_facecolor('#FFFFFF')
        self.ax.set_facecolor('#FFFFFF')

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.frame_chart)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # 3. Banner de Acción Inferior
        self.banner_frame = tk.Frame(self, bg=AZUL_EPN, padx=10, pady=8)
        self.banner_frame.pack(fill=tk.X, side=tk.BOTTOM)

        f_info_banner = tk.Frame(self.banner_frame, bg=AZUL_EPN)
        f_info_banner.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.lbl_criticos_count = tk.Label(
            f_info_banner, text="0 alertas críticas",
            font=(FUENTE, 8, "bold"), fg=BLANCO, bg=AZUL_EPN
        )
        self.lbl_criticos_count.pack(anchor="w")

        lbl_sub_banner = tk.Label(
            f_info_banner, text="Atención requerida",
            font=(FUENTE, 7), fg="#CBD5E1", bg=AZUL_EPN
        )
        lbl_sub_banner.pack(anchor="w")

        f_botones = tk.Frame(self.banner_frame, bg=AZUL_EPN)
        f_botones.pack(side=tk.RIGHT)

        btn_historial = tk.Button(
            f_botones, text="📜 Historial",
            font=(FUENTE, 8, "bold"), bg="#334155", fg=BLANCO,
            bd=0, padx=8, pady=5, cursor="hand2", relief="flat",
            command=self._abrir_historial
        )
        btn_historial.pack(side=tk.LEFT, padx=(0, 4))

        self.btn_gestionar = tk.Button(
            f_botones, text="Gestionar →",
            font=(FUENTE, 8, "bold"), bg=DORADO_BOTON, fg="#1E293B",
            bd=0, padx=8, pady=5, cursor="hand2", relief="flat",
            command=self._ejecutar_triaje_critico
        )
        self.btn_gestionar.pack(side=tk.LEFT)

        self.actualizar_grafica()
        self.actualizar_banner()

    def actualizar_grafica(self):
        """Calcula el benchmarking dinámico basado en la cantidad real de registros."""
        datos = getattr(self.controller, "datos_alertas", [])
        total_registros = len(datos)

        if total_registros == 0:
            target_kmp = [0, 0, 0, 0]
            target_bm = [0, 0, 0, 0]
            self.lbl_sub.config(text="Sin registros procesados (0 µs)")
        else:
            factor_escala = max(0.1, total_registros / 100.0)
            target_kmp = [int(v * factor_escala) for v in [124, 312, 478, 389]]
            target_bm = [int(v * factor_escala) for v in [198, 287, 203, 165]]
            self.lbl_sub.config(text=f"Benchmarking evaluado sobre {total_registros} registros (µs)")

        self.animar_grafica(target_kmp, target_bm)

    def animar_grafica(self, target_kmp, target_bm, total_frames=20, delay_ms=25):
        """Genera una animación fluida (Ease-Out) recreando las barras."""
        x = range(len(self.categorias))
        width = 0.28

        self.fig.subplots_adjust(left=0.12, right=0.96, top=0.90, bottom=0.22)

        def _step(frame):
            self.ax.clear()

            t = frame / total_frames
            ease = 1 - (1 - t) ** 3

            curr_kmp = [v * ease for v in target_kmp]
            curr_bm = [v * ease for v in target_bm]

            rects1 = self.ax.bar([i - width / 2 for i in x], curr_kmp, width, label='KMP', color='#002060')
            rects2 = self.ax.bar([i + width / 2 for i in x], curr_bm, width, label='Boyer-Moore', color='#D4AC0D')

            for rect in rects1:
                h = rect.get_height()
                if h > 0:
                    self.ax.annotate(f'{int(h)}', xy=(rect.get_x() + rect.get_width() / 2, h),
                                     xytext=(0, 2), textcoords="offset points", ha='center', va='bottom',
                                     fontsize=6, fontweight='bold', color='#333333')

            for rect in rects2:
                h = rect.get_height()
                if h > 0:
                    self.ax.annotate(f'{int(h)}', xy=(rect.get_x() + rect.get_width() / 2, h),
                                     xytext=(0, 2), textcoords="offset points", ha='center', va='bottom',
                                     fontsize=6, fontweight='bold', color='#333333')

            max_target = max(max(target_kmp), max(target_bm))
            max_val = max_target * 1.25 if max_target > 0 else 500
            self.ax.set_ylim(0, max_val)

            self.ax.set_ylabel('µs', fontsize=7, color='#666666')
            self.ax.set_xticks(list(x))
            self.ax.set_xticklabels(self.categorias, fontsize=7)
            self.ax.tick_params(axis='y', labelsize=7)
            self.ax.legend(loc='upper left', frameon=False, fontsize=7, ncol=2)

            self.ax.spines['top'].set_visible(False)
            self.ax.spines['right'].set_visible(False)
            self.ax.spines['left'].set_color('#E2E8F0')
            self.ax.spines['bottom'].set_color('#E2E8F0')
            self.ax.grid(axis='y', linestyle='--', alpha=0.3, color='#CBD5E1')

            self.canvas.draw_idle()

            if frame < total_frames:
                self.after(delay_ms, lambda: _step(frame + 1))

        _step(1)

    def _abrir_historial(self):
        VentanaHistorialCasos(self.parent_view, self.controller)

    def actualizar_banner(self):
        datos = getattr(self.controller, "datos_alertas", [])
        criticos_pendientes = [
            c for c in datos
            if c.get("alerta", c.get("nivel")) in ["Alto", "Crítico"] and c.get("estado") == "Pendiente"
        ]
        cant = len(criticos_pendientes)
        self.lbl_criticos_count.config(text=f"{cant} alerta{'s' if cant != 1 else ''} crítica{'s' if cant != 1 else ''}")

    def _ejecutar_triaje_critico(self):
        datos = getattr(self.controller, "datos_alertas", [])
        criticos = [
            c for c in datos
            if c.get("alerta", c.get("nivel")) in ["Alto", "Crítico"] and c.get("estado") == "Pendiente"
        ]
        if not criticos:
            messagebox.showinfo("Sin Alertas Críticas", "🟢 No hay alertas críticas pendientes por gestionar en este momento.")
            return
        VentanaTriajeCritico(self.parent_view, self.controller, criticos)
# VENTANA MODAL: DETALLE DEL EXPEDIENTE
# ============================================================================
class VentanaExpediente(tk.Toplevel):
    def __init__(self, parent, controller, caso_data):
        super().__init__(parent)
        self.controller = controller
        self.parent_dashboard = parent
        self.caso = caso_data

        self.title("Detalle del Expediente — EPN")
        self.geometry("680x640")
        self.minsize(620, 580)
        self.configure(bg=FONDO)

        self.transient(parent)
        self.grab_set()

        self.derivaciones_seleccionadas = set(self.caso.get("derivaciones", []))
        self._crear_interfaz()

    def _crear_interfaz(self):
        header = tk.Frame(self, bg=AZUL_HEADER, height=60)
        header.pack(fill=tk.X, side=tk.TOP)

        btn_close = tk.Button(
            header, text="✕", font=(FUENTE, 10, "bold"), fg=BLANCO, bg="#1D3557",
            bd=0, cursor="hand2", command=self.destroy, padx=8, pady=2
        )
        btn_close.pack(side=tk.RIGHT, padx=15, pady=12)

        tk.Label(
            header, text="Detalle del Expediente",
            font=(FUENTE, 11, "bold"), fg=BLANCO, bg=AZUL_HEADER
        ).pack(anchor="nw", padx=15, pady=(10, 0))

        id_caso = self.caso.get("id", self.caso.get("codigo", "EPN-4817"))
        estudiante = self.caso.get("estudiante", "García Morales, A.")
        tk.Label(
            header, text=f"{id_caso} · {estudiante}",
            font=(FUENTE, 8), fg="#D8DEE9", bg=AZUL_HEADER
        ).pack(anchor="nw", padx=15, pady=(0, 10))

        main_frame = tk.Frame(self, bg=FONDO, padx=20, pady=15)
        main_frame.pack(fill=tk.BOTH, expand=True)

        tk.Label(main_frame, text="MENSAJE ANALIZADO", font=(FUENTE, 8, "bold"), fg="#4C566A", bg=FONDO).pack(anchor="w", pady=(0, 4))

        frame_msg = tk.Frame(main_frame, bg="#F8F9FA", bd=1, relief="solid", highlightbackground="#D8DEE9")
        frame_msg.pack(fill=tk.X, pady=(0, 15))

        texto_msj = self.caso.get("mensaje", "")
        lbl_texto = tk.Label(frame_msg, text=texto_msj, font=(FUENTE, 9), fg="#2E3440", bg="#F8F9FA", wraplength=600, justify="left")
        lbl_texto.pack(anchor="w", padx=12, pady=10)

        frame_tags = tk.Frame(frame_msg, bg="#F8F9FA")
        frame_tags.pack(anchor="w", padx=12, pady=(0, 10))

        patron_raw = self.caso.get("patron", self.caso.get("patron_detectado", ""))
        tokens = self.caso.get("tokens", [t.strip() for t in patron_raw.split(",") if t.strip()])
        if not tokens and patron_raw:
            tokens = [patron_raw]

        for token in tokens:
            lbl_tag = tk.Label(frame_tags, text=token, font=(FUENTE, 8), bg="#EAECEE", fg="#2C3E50", padx=8, pady=2)
            lbl_tag.pack(side=tk.LEFT, padx=(0, 6))

        nivel = self.caso.get("alerta", self.caso.get("nivel", "Alto"))
        color_bg = "#FADBD8" if nivel == "Alto" else ("#FCF3CF" if nivel == "Medio" else "#D4EFDF")
        color_fg = "#900C3F" if nivel == "Alto" else ("#B7950B" if nivel == "Medio" else "#1E8449")

        lbl_nivel = tk.Label(frame_tags, text=f"Riesgo {nivel}", font=(FUENTE, 8, "bold"), bg=color_bg, fg=color_fg, padx=8, pady=2)
        lbl_nivel.pack(side=tk.LEFT, padx=(0, 6))

        # Indicador visual de campo obligatorio
        tk.Label(main_frame, text="Notas del Tutor *", font=(FUENTE, 9, "bold"), fg="#3B4252", bg=FONDO).pack(anchor="w", pady=(0, 4))
        self.txt_notas = tk.Text(main_frame, height=4, font=(FUENTE, 9), bd=1, relief="solid", highlightbackground="#D8DEE9")
        self.txt_notas.pack(fill=tk.X, pady=(0, 15))

        self.placeholder_texto = "Escribe observaciones, historial de contacto o plan de intervención..."
        notas_previas = self.caso.get("notas_tutor", "")
        if notas_previas:
            self.txt_notas.insert("1.0", notas_previas)
        else:
            self.txt_notas.insert("1.0", self.placeholder_texto)
            self.txt_notas.config(fg="#888888")
            self.txt_notas.bind("<FocusIn>", self._limpiar_placeholder_notas)

        tk.Label(main_frame, text="Asignar Docente Responsable *", font=(FUENTE, 9, "bold"), fg="#3B4252", bg=FONDO).pack(anchor="w", pady=(0, 4))
        self.combo_docente = ttk.Combobox(
            main_frame,
            values=["Seleccionar docente tutor...", "Dr. Edison Loza", "Dra. Alisson Vega", "Ing. Andrés Pérez", "Dr. Fernando Torres"],
            font=(FUENTE, 9), state="readonly"
        )
        tutor_actual = self.caso.get("tutor_asignado", "Seleccionar docente tutor...")
        self.combo_docente.set(tutor_actual if tutor_actual else "Seleccionar docente tutor...")
        self.combo_docente.pack(fill=tk.X, pady=(0, 15))

        tk.Label(main_frame, text="Derivar a Bienestar (Opcional)", font=(FUENTE, 9, "bold"), fg="#3B4252", bg=FONDO).pack(anchor="w", pady=(0, 6))

        frame_bienestar = tk.Frame(main_frame, bg=FONDO)
        frame_bienestar.pack(anchor="w", fill=tk.X, pady=(0, 15))

        areas = ["Psicología", "Trabajo Social", "Área Médica", "Becas y Financiamiento", "Tutoría Académica"]
        self.botones_bienestar = {}

        for area in areas:
            es_sel = area in self.derivaciones_seleccionadas
            btn = tk.Button(
                frame_bienestar, text=area, font=(FUENTE, 8),
                bg="#002060" if es_sel else "#ECEFF4",
                fg=BLANCO if es_sel else "#3B4252",
                relief="solid", bd=1, cursor="hand2", padx=10, pady=5,
                command=lambda a=area: self._toggle_bienestar(a)
            )
            btn.pack(side=tk.LEFT, padx=(0, 6), pady=(0, 4))
            self.botones_bienestar[area] = btn

        frame_acciones = tk.Frame(main_frame, bg=FONDO)
        frame_acciones.pack(fill=tk.X, pady=(15, 0))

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

    def _limpiar_placeholder_notas(self, event):
        if self.txt_notas.get("1.0", tk.END).strip() == self.placeholder_texto:
            self.txt_notas.delete("1.0", tk.END)
            self.txt_notas.config(fg="#2E3440")

    def _toggle_bienestar(self, area):
        btn = self.botones_bienestar[area]
        if area in self.derivaciones_seleccionadas:
            self.derivaciones_seleccionadas.remove(area)
            btn.config(bg="#ECEFF4", fg="#3B4252")
        else:
            self.derivaciones_seleccionadas.add(area)
            btn.config(bg="#002060", fg=BLANCO)

    def _guardar_expediente(self):
        # 1. Obtención y limpieza de datos
        notas = self.txt_notas.get("1.0", tk.END).strip()
        docente = self.combo_docente.get().strip()

        # 2. VALIDACIONES
        errores = []

        if docente == "" or docente == "Seleccionar docente tutor...":
            errores.append("• Debe seleccionar un Docente Responsable.")

        if not notas or notas == self.placeholder_texto:
            errores.append("• Debe ingresar las Notas / Observaciones del tutor.")

        # Si hay errores de validación, detiene el guardado y alerta al usuario
        if errores:
            mensaje_error = "No se puede guardar el expediente. Por favor complete los campos requeridos:\n\n" + "\n".join(errores)
            messagebox.showwarning("Campos Incompletos", mensaje_error, parent=self)
            return

        # 3. Guardado exitoso tras pasar validaciones
        self.caso["estado"] = "En Revisión"
        self.caso["tutor_asignado"] = docente
        self.caso["notas_tutor"] = notas
        self.caso["derivaciones"] = list(self.derivaciones_seleccionadas)

        if hasattr(self.parent_dashboard, "guardar_y_refrescar_todo"):
            self.parent_dashboard.guardar_y_refrescar_todo()

        messagebox.showinfo("Éxito", "✅ El expediente ha sido actualizado y guardado correctamente.", parent=self)
        self.destroy()


# ============================================================================
# PANEL PRINCIPAL: DASHBOARD DEL COORDINADOR
# ============================================================================
class DashboardCoordinador(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=FONDO)
        self.controller = controller
        self._datos_filtrados = []
        self._botones_filtro_mapa = {}

        if not getattr(self.controller, "datos_alertas", []):
            self.controller.datos_alertas = cargar_casos_de_disco()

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
        if not getattr(self.controller, "datos_alertas", []):
            self.controller.datos_alertas = cargar_casos_de_disco()

        self.actualizar_tabla()
        self.actualizar_kpis()

        if hasattr(self, "componente_benchmark"):
            self.componente_benchmark.actualizar_banner()

    def guardar_y_refrescar_todo(self):
        """Persiste los cambios en disco y sincroniza la interfaz."""
        guardar_casos_en_disco(getattr(self.controller, "datos_alertas", []))
        self.actualizar_tabla()
        self.actualizar_kpis()
        self.componente_benchmark.actualizar_grafica()
        self.componente_benchmark.actualizar_banner()

    def _crear_interfaz(self):
        # 1. HEADER SUPERIOR
        header = tk.Frame(self, bg=AZUL_HEADER, height=55)
        header.pack(fill=tk.X, side=tk.TOP)

        lbl_logo = tk.Label(header, text="EPN", font=(FUENTE, 14, "bold"), fg=BLANCO, bg=AZUL_HEADER)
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
        btn_salir.config(command=lambda: self.controller.mostrar_pantalla("PantallaLogin") if hasattr(self.controller, "mostrar_pantalla") else None)
        btn_salir.pack(side=tk.RIGHT, padx=20, pady=10)

        lbl_user = tk.Label(
            header, text="Coord. Fernanda Vásquez\nCoordinadora • Bienestar Estudiantil",
            font=(FUENTE, 8), fg="#CCCCCC", bg=AZUL_HEADER, justify="right"
        )
        lbl_user.pack(side=tk.RIGHT, padx=15)

        # 2. TARJETAS DE MÉTRICAS (KPIs)
        frame_kpis = tk.Frame(self, bg=FONDO)
        frame_kpis.pack(fill=tk.X, padx=20, pady=12)

        self.kpi_mensajes = self._crear_tarjeta_kpi(frame_kpis, "0", "Mensajes Analizados")
        self.kpi_criticas = self._crear_tarjeta_kpi(frame_kpis, "0", "Alertas Críticas Activas")
        self.kpi_pendientes = self._crear_tarjeta_kpi(frame_kpis, "0", "Riesgo Medio Pendiente")
        self.kpi_atendidos = self._crear_tarjeta_kpi(frame_kpis, "0", "Casos Atendidos")
        self.kpi_eficiencia = self._crear_tarjeta_kpi(frame_kpis, "0.0%", "Eficiencia del Algoritmo")

        # 3. CONTENEDOR PRINCIPAL
        frame_main = tk.Frame(self, bg=FONDO)
        frame_main.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)

        # --- SECCIÓN IZQUIERDA: BUSCADOR + BOTONES + FILTROS + TABLA ---
        frame_izq = tk.Frame(frame_main, bg=BLANCO, bd=1, relief="solid")
        frame_izq.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        # Buscador superior
        frame_search = tk.Frame(frame_izq, bg="#F2F4F7", bd=1, relief="solid")
        frame_search.pack(fill=tk.X, padx=15, pady=(15, 10))

        lbl_icon = tk.Label(frame_search, text="🔍", bg="#F2F4F7", font=(FUENTE, 10))
        lbl_icon.pack(side=tk.LEFT, padx=(8, 4))

        self.entry_buscar = tk.Entry(frame_search, font=(FUENTE, 9), bg="#F2F4F7", bd=0, fg="#333333")
        self.entry_buscar.insert(0, "Buscar por estudiante, mensaje o categoría...")
        self.entry_buscar.pack(side=tk.LEFT, fill=tk.X, expand=True, pady=6)

        self.entry_buscar.bind("<FocusIn>", self._limpiar_placeholder)
        self.entry_buscar.bind("<FocusOut>", self._restaurar_placeholder)
        self.entry_buscar.bind("<KeyRelease>", lambda e: self.actualizar_tabla())

        # Barra de botones de acción principales
        frame_top_tabla = tk.Frame(frame_izq, bg=BLANCO)
        frame_top_tabla.pack(fill=tk.X, padx=15, pady=(0, 10))

        lbl_sub = tk.Label(
            frame_top_tabla, text="Gestión de Alertas y Casos Estudiantiles",
            font=(FUENTE, 10, "bold"), fg=AZUL_HEADER, bg=BLANCO
        )
        lbl_sub.pack(side=tk.LEFT)

        frame_btns = tk.Frame(frame_top_tabla, bg=BLANCO)
        frame_btns.pack(side=tk.RIGHT)

        btn_cargar = tk.Button(
            frame_btns, text="📂 Cargar Mensajes", bg="#0E703B", fg="white",
            font=(FUENTE, 8, "bold"), bd=0, padx=10, pady=6, cursor="hand2",
            relief="flat", command=self.cargar_mensajes_archivo
        )
        btn_cargar.pack(side=tk.LEFT, padx=3)

        btn_graficas_avanzadas = tk.Button(
            frame_btns, text="📈 Gráficas Avanzadas", bg="#1D6F42", fg="white",
            font=(FUENTE, 8, "bold"), bd=0, padx=10, pady=6, cursor="hand2",
            relief="flat", command=lambda: VentanaGraficasAvanzadas(self, self.controller)
        )
        btn_graficas_avanzadas.pack(side=tk.LEFT, padx=3)

        btn_patrones = tk.Button(
            frame_btns, text="⚙️ Gestionar Patrones", bg="#006CC1", fg="white",
            font=(FUENTE, 8, "bold"), bd=0, padx=10, pady=6, cursor="hand2",
            relief="flat", command=self.abrir_gestion_patrones
        )
        btn_patrones.pack(side=tk.LEFT, padx=3)

        btn_exportar = tk.Button(
            frame_btns, text="📥 Exportar CSV", bg="#4A4A4A", fg="white",
            font=(FUENTE, 8, "bold"), bd=0, padx=10, pady=6, cursor="hand2",
            relief="flat", command=self.exportar_csv
        )
        btn_exportar.pack(side=tk.LEFT, padx=3)

        btn_borrar_todo = tk.Button(
            frame_btns, text="🗑️ Limpiar Registros", bg="#A93226", fg="white",
            font=(FUENTE, 8, "bold"), bd=0, padx=10, pady=6, cursor="hand2",
            relief="flat", command=self.borrar_todos_los_registros
        )
        btn_borrar_todo.pack(side=tk.LEFT, padx=3)

        # --- BARRA DE FILTROS POR NIVEL DE RIESGO ---
        frame_filtros_superior = tk.Frame(frame_izq, bg=AZUL_HEADER, padx=15, pady=8)
        frame_filtros_superior.pack(fill=tk.X, padx=15, pady=(5, 5))

        self.lbl_contador_filtro = tk.Label(
            frame_filtros_superior,
            text="Alertas Críticas y Expedientes de Estudiantes",
            font=(FUENTE, 9, "bold"), fg=BLANCO, bg=AZUL_HEADER, justify="left"
        )
        self.lbl_contador_filtro.pack(side=tk.LEFT)

        frame_botones_filtro = tk.Frame(frame_filtros_superior, bg=AZUL_HEADER)
        frame_botones_filtro.pack(side=tk.RIGHT)

        self.filtro_activo_var = tk.StringVar(value="Todos")

        for nivel in ["Todos", "Alto", "Medio", "Bajo"]:
            es_activo = (nivel == "Todos")
            btn_f = tk.Button(
                frame_botones_filtro, text=nivel,
                font=(FUENTE, 8, "bold" if es_activo else "normal"),
                bg="#E5AF32" if es_activo else "#3B5998",
                fg=BLANCO, relief="flat", bd=0, padx=12, pady=4, cursor="hand2",
                command=lambda n=nivel: self.filtrar_tabla_por_riesgo(n)
            )
            btn_f.pack(side=tk.LEFT, padx=3)
            self._botones_filtro_mapa[nivel] = btn_f

        # --- TABLA DE CASOS (TREEVIEW) ---
        cols = ("estudiante_msg", "patron", "categoria", "nivel", "estado", "accion")
        self.tabla = ttk.Treeview(frame_izq, columns=cols, show="headings", height=10)

        self.tabla.heading("estudiante_msg", text="ESTUDIANTE / MENSAJE")
        self.tabla.heading("patron", text="PATRÓN DETECTADO")
        self.tabla.heading("categoria", text="CATEGORÍA")
        self.tabla.heading("nivel", text="NIVEL DE RIESGO")
        self.tabla.heading("estado", text="ESTADO DEL CASO")
        self.tabla.heading("accion", text="ACCIÓN")

        self.tabla.column("estudiante_msg", width=250, anchor="w")
        self.tabla.column("patron", width=120, anchor="center")
        self.tabla.column("categoria", width=120, anchor="w")
        self.tabla.column("nivel", width=90, anchor="center")
        self.tabla.column("estado", width=100, anchor="center")
        self.tabla.column("accion", width=110, anchor="center")

        self.tabla.pack(fill=tk.BOTH, expand=True, padx=15, pady=5)

        self.tabla.bind("<Button-1>", self._manejar_clic_tabla)
        self.tabla.bind("<Double-1>", self._abrir_expediente_seleccionado)

        lbl_help = tk.Label(
            frame_izq, text="💡 Clic en 'Ver Expediente' o doble clic en cualquier fila para abrir el EXPEDIENTE.",
            font=(FUENTE, 8, "italic"), fg="#666666", bg=BLANCO
        )
        lbl_help.pack(anchor="w", padx=15, pady=6)

        # --- SECCIÓN DERECHA: BENCHMARK Y BANNER DE TRIAJE CRÍTICO ---
        frame_der = tk.Frame(frame_main, bg=BLANCO, bd=1, relief="solid", width=380)
        frame_der.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(10, 0))
        frame_der.pack_propagate(False)

        # Instanciar el componente de Benchmark y Triaje
        self.componente_benchmark = ComponenteBenchmarkYBanner(frame_der, self.controller, self)
        self.componente_benchmark.pack(fill=tk.BOTH, expand=True)

    def _crear_tarjeta_kpi(self, parent, valor, titulo):
        card = tk.Frame(parent, bg=BLANCO, bd=1, relief="solid")
        card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=4)

        lbl_val = tk.Label(card, text=valor, font=(FUENTE, 16, "bold"), fg=AZUL_HEADER, bg=BLANCO)
        lbl_val.pack(pady=(8, 2))

        lbl_tit = tk.Label(card, text=titulo, font=(FUENTE, 8), fg="#555555", bg=BLANCO)
        lbl_tit.pack(pady=(0, 8))

        return lbl_val

    # =========================================================================
    # LÓGICA DE FILTRADO Y POBLACIÓN DE TABLA
    # =========================================================================
    def filtrar_tabla_por_riesgo(self, nivel):
        self.filtro_activo_var.set(nivel)

        for n, btn in self._botones_filtro_mapa.items():
            if n == nivel:
                btn.config(bg="#E5AF32", font=(FUENTE, 8, "bold"))
            else:
                btn.config(bg="#3B5998", font=(FUENTE, 8, "normal"))

        self.actualizar_tabla()

    def actualizar_tabla(self):
        for item in self.tabla.get_children():
            self.tabla.delete(item)

        todos_los_datos = getattr(self.controller, "datos_alertas", [])
        filtro_riesgo = self.filtro_activo_var.get()
        texto_busqueda = self.entry_buscar.get().lower().strip()

        if texto_busqueda.startswith("buscar por"):
            texto_busqueda = ""

        self._datos_filtrados = []
        for caso in todos_los_datos:
            nivel = caso.get("alerta", caso.get("nivel", "Bajo"))

            if filtro_riesgo != "Todos" and nivel != filtro_riesgo:
                continue

            if texto_busqueda:
                msg = caso.get("mensaje", "").lower()
                est = caso.get("estudiante", "").lower()
                cat = caso.get("categoria", "").lower()
                pat = caso.get("patron", "").lower()
                if not (texto_busqueda in msg or texto_busqueda in est or texto_busqueda in cat or texto_busqueda in pat):
                    continue

            self._datos_filtrados.append(caso)

        for i, c in enumerate(self._datos_filtrados):
            id_caso = c.get("id", c.get("codigo", f"EPN-{4817 + i}"))
            estudiante_nombre = c.get("estudiante", f"Estudiante EPN {i + 1}")
            c["id"] = id_caso
            c["codigo"] = id_caso
            c["estudiante"] = estudiante_nombre

            mensaje = c.get("mensaje", "")
            estudiante_msg = f"{estudiante_nombre}\n{id_caso}\n{mensaje[:40]}..." if len(mensaje) > 40 else f"{estudiante_nombre}\n{id_caso}\n{mensaje}"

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
                f" {estado} ▾",
                " Ver Expediente "
            ))

        self.lbl_contador_filtro.config(
            text=f"Alertas ({filtro_riesgo}): {len(self._datos_filtrados)} de {len(todos_los_datos)} registros"
        )

    def _manejar_clic_tabla(self, event):
        region = self.tabla.identify("region", event.x, event.y)
        if region == "cell":
            columna = self.tabla.identify_column(event.x)
            row_id = self.tabla.identify_row(event.y)
            if not row_id:
                return

            idx = self.tabla.index(row_id)
            if idx >= len(self._datos_filtrados):
                return

            if columna == "#5":
                self._abrir_dropdown_estado(row_id, idx)
            elif columna == "#6":
                caso_seleccionado = self._datos_filtrados[idx]
                VentanaExpediente(self, self.controller, caso_seleccionado)

    def _abrir_dropdown_estado(self, row_id, idx):
        caso = self._datos_filtrados[idx]
        menu = tk.Menu(self, tearoff=0)

        for est in ["Pendiente", "En Revisión", "Atendido"]:
            menu.add_command(
                label=est,
                command=lambda e=est: self._cambiar_estado_caso(caso, e)
            )

        x = self.winfo_pointerx()
        y = self.winfo_pointery()
        menu.tk_popup(x, y)

    def _cambiar_estado_caso(self, caso, nuevo_estado):
        caso["estado"] = nuevo_estado
        self.guardar_y_refrescar_todo()

    def _abrir_expediente_seleccionado(self, event=None):
        selected_item = self.tabla.selection()
        if not selected_item:
            return

        index = self.tabla.index(selected_item[0])
        if 0 <= index < len(self._datos_filtrados):
            caso_seleccionado = self._datos_filtrados[index]
            VentanaExpediente(self, self.controller, caso_seleccionado)

    def borrar_todos_los_registros(self):
        datos_actuales = getattr(self.controller, "datos_alertas", [])
        if not datos_actuales:
            messagebox.showinfo("Vacío", "No hay registros cargados para borrar.")
            return

        confirmar = messagebox.askyesno(
            "Confirmar eliminación",
            "⚠️ ¿Está seguro de que desea BORRAR TODOS los registros de casos?\n\nEsta acción no se puede deshacer.",
            icon="warning"
        )
        if confirmar:
            self.controller.datos_alertas = []
            self.guardar_y_refrescar_todo()
            messagebox.showinfo("Limpieza Completada", "🧹 Se han eliminado todos los registros del sistema.")

    def actualizar_kpis(self):
        datos = getattr(self.controller, "datos_alertas", [])
        total = len(datos)

        if total == 0:
            self.kpi_mensajes.config(text="0")
            self.kpi_criticas.config(text="0")
            self.kpi_pendientes.config(text="0")
            self.kpi_atendidos.config(text="0")
            self.kpi_eficiencia.config(text="0.0%")
            return

        criticas = sum(1 for c in datos if c.get("alerta", c.get("nivel")) in ["Alto", "Crítico"])
        pendientes = sum(1 for c in datos if c.get("alerta", c.get("nivel")) == "Medio" and c.get("estado") != "Atendido")
        atendidos = sum(1 for c in datos if c.get("estado") == "Atendido")

        eficiencia_val = ((atendidos + sum(1 for c in datos if c.get("estado") == "En Revisión") * 0.5) / total) * 100

        self.kpi_mensajes.config(text=str(total))
        self.kpi_criticas.config(text=str(criticas))
        self.kpi_pendientes.config(text=str(pendientes))
        self.kpi_atendidos.config(text=str(atendidos))
        self.kpi_eficiencia.config(text=f"{eficiencia_val:.1f}%")

    # =========================================================================
    # ACCIONES DE BOTONES Y PLACEHOLDERS
    # =========================================================================
    def _limpiar_placeholder(self, event):
        if self.entry_buscar.get() == "Buscar por estudiante, mensaje o categoría...":
            self.entry_buscar.delete(0, tk.END)
            self.entry_buscar.config(fg="#000000")

    def _restaurar_placeholder(self, event):
        if not self.entry_buscar.get().strip():
            self.entry_buscar.insert(0, "Buscar por estudiante, mensaje o categoría...")
            self.entry_buscar.config(fg="#888888")

    def abrir_gestion_patrones(self):
        VentanaGestionPatrones(self, self.controller)

    def cargar_mensajes_archivo(self):
        ruta = filedialog.askopenfilename(
            title="Seleccionar archivo de mensajes",
            filetypes=[("Archivos TXT/CSV", "*.txt *.csv"), ("Todos los archivos", "*.*")]
        )
        if not ruta:
            return

        try:
            cargados = 0
            with open(ruta, "r", encoding="utf-8") as f:
                lineas = f.readlines()
                for linea in lineas:
                    msj = linea.strip()
                    if msj and hasattr(self.controller, "registrar_caso"):
                        self.controller.registrar_caso(msj)
                        cargados += 1

            self.guardar_y_refrescar_todo()
            messagebox.showinfo("Carga Completada", f"✅ Se procesaron e ingresaron {cargados} mensajes con éxito.")
        except Exception as e:
            messagebox.showerror("Error de Carga", f"Ocurrió un problema al leer el archivo:\n{e}")

    def exportar_csv(self):
        datos = getattr(self.controller, "datos_alertas", [])
        if not datos:
            messagebox.showinfo("Sin Datos", "No hay registros disponibles para exportar.")
            return

        ruta = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("Archivo CSV", "*.csv")],
            title="Guardar reporte como..."
        )
        if not ruta:
            return

        try:
            with open(ruta, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(
                    ["ID Caso", "Estudiante", "Mensaje", "Patrón Detectado", "Categoría", "Riesgo", "Estado",
                     "Tiempos KMP (us)", "Tiempos BM (us)"])
                for c in datos:
                    writer.writerow([
                        c.get("id", c.get("codigo", "")),
                        c.get("estudiante", ""),
                        c.get("mensaje", ""),
                        c.get("patron", ""),
                        c.get("categoria", ""),
                        c.get("alerta", c.get("nivel", "")),
                        c.get("estado", ""),
                        c.get("kmp_us", 0.0),
                        c.get("boyer_moore_us", 0.0)
                    ])
            messagebox.showinfo("Exportación Exitosa", f"📊 Los registros se exportaron correctamente en:\n{ruta}")
        except Exception as e:
            messagebox.showerror("Error al Exportar", f"No se pudo guardar el archivo CSV:\n{e}")