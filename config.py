# ============================================================================
# MÓDULO CONFIGURACIÓN: PALETA INSTITUCIONAL, ESTILOS Y CONSTANTES GLOBAL
# ============================================================================

import platform

# ----------------------------------------------------------------------------
# 1. PALETA DE COLORES INSTITUCIONAL EPN
# ----------------------------------------------------------------------------
AZUL_EPN = "#003366"
AZUL_HEADER = "#002244"
FONDO = "#F4F6F9"
DORADO = "#D4AF37"
DORADO_HOVER = "#E6B800"
BLANCO = "#FFFFFF"
BORDE = "#E2E8F0"
TEXTO = "#2D3748"
TEXTO_SEC = "#718096"
FILA_ALT = "#F8FAFC"

# Estilos de etiquetas de nivel de riesgo (Background / Foreground)
BADGE = {
    "Alto":  {"bg": "#FED7D7", "fg": "#C53030"},
    "Medio": {"bg": "#FEEBC8", "fg": "#C05621"},
    "Bajo":  {"bg": "#C6F6D5", "fg": "#22543D"},
}

# ----------------------------------------------------------------------------
# 2. TIPOGRAFÍA ADAPTATIVA MULTIPLATAFORMA
# ----------------------------------------------------------------------------
# Garantiza un renderizado impecable tanto en Windows como en Linux (Ubuntu) y macOS
SO = platform.system()
if SO == "Windows":
    FUENTE = "Segoe UI"
elif SO == "Darwin":  # macOS
    FUENTE = "Helvetica Neue"
else:  # Linux / Unix
    FUENTE = "DejaVu Sans"

# ----------------------------------------------------------------------------
# 3. CONSTANTES GENERALES DE LA APLICACIÓN
# ----------------------------------------------------------------------------
TITULO_SISTEMA = "Sistema de Detección Temprana y Analítica de Bienestar — EPN"
VENTANA_ANCHO = 1200
VENTANA_ALTO = 720
VENTANA_MIN_ANCHO = 1024
VENTANA_MIN_ALTO = 650