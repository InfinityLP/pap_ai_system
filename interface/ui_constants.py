C_BG = "#080E12"
C_SIDEBAR = "#0F171E"
C_CARD = "#121C26"
C_ACCENT = "#00F5D4"
C_VIOLET = "#8B5CF6"
C_TEXT = "#F5F8F8"
C_TEXT_DIM = "#94A3B8"
C_BORDER = "#1E293B"
C_SUCCESS = "#22C55E"
C_WARN = "#F59E0B"
C_DANGER = "#EF4444"

T = {
    "dashboard": {"PT": "Dashboard", "ES": "Panel"},
    "dashboard_main": {"PT": "DASHBOARD PRINCIPAL", "ES": "PANEL PRINCIPAL"},
    "analysis_tab": {"PT": "Análise de Frutas", "ES": "Análisis de Frutas"},
    "analysis_title": {"PT": "ANÁLISE DE FRUTAS", "ES": "ANÁLISIS DE FRUTAS"},
    "assistant_tab": {"PT": "Assistente IA", "ES": "Asistente IA"},
    "assistant_title": {"PT": "ASSISTENTE IA", "ES": "ASISTENTE IA"},
    "history_tab": {"PT": "Histórico", "ES": "Historial"},
    "history_title": {"PT": "HISTÓRICO DE ANÁLISES", "ES": "HISTORIAL DE ANÁLISIS"},
    "config_tab": {"PT": "Configurações", "ES": "Configuración"},
    "config_title": {"PT": "CONFIGURAÇÕES DO SISTEMA", "ES": "CONFIGURACIÓN DEL SISTEMA"},
    "vision": {"PT": "VISÃO ARTIFICIAL", "ES": "VISIÓN ARTIFICIAL"},
    "load_file": {"PT": "📁 CARREGAR FICHEIRO", "ES": "📁 CARGAR ARCHIVO"},
    "connect_cam": {"PT": "📷 LIGAR CÂMARA", "ES": "📷 CONECTAR CÁMARA"},
    "capture": {"PT": "📸 CAPTURAR", "ES": "📸 CAPTURAR"},
    "back": {"PT": "⬅ VOLTAR", "ES": "⬅ VOLVER"},
    "top3": {"PT": "TOP 3 RESULTADOS", "ES": "TOP 3 RESULTADOS"},
    "quick_stats": {"PT": "📊  RESUMO RÁPIDO", "ES": "📊  RESUMEN RÁPIDO"},
    "total_analyses": {"PT": "Total de Análises", "ES": "Total de Análisis"},
    "ai_model": {"PT": "Modelo IA", "ES": "Modelo IA"},
    "avg_precision": {"PT": "Precisão Média", "ES": "Precisión Media"},
    "language_lbl": {"PT": "Idioma", "ES": "Idioma"},
    "open_assistant": {"PT": "🤖  ABRIR ASSISTENTE IA", "ES": "🤖  ABRIR ASISTENTE IA"},
    "no_analysis": {"PT": "Nenhuma análise realizada.\nVá ao Dashboard para digitalizar.", "ES": "No hay análisis.\nVe al Panel para escanear."},
    "go_dashboard": {"PT": "⬅ IR AO DASHBOARD", "ES": "⬅ IR AL PANEL"},
    "export_pdf": {"PT": "📄 EXPORTAR PDF", "ES": "📄 EXPORTAR PDF"},
    "assistant_header": {"PT": "🤖  ASSISTENTE AETHERFLORA", "ES": "🤖  ASISTENTE AETHERFLORA"},
    "clear": {"PT": "🧹 LIMPAR", "ES": "🧹 LIMPIAR"},
    "welcome": {"PT": "✨ **AetherFlora Assistente Ativo.** Pergunta-me sobre frutas, nutrição, ciência ou qualquer tema!", "ES": "✨ **AetherFlora Asistente Activo.** ¡Pregúntame sobre frutas, nutrición, ciencia o cualquier tema!"},
    "placeholder": {"PT": "Pergunta o que quiseres...", "ES": "Pregunta lo que quieras..."},
    "chip_fruits": {"PT": "🍎 FRUTAS", "ES": "🍎 FRUTAS"},
    "chip_nutrition": {"PT": "🥗 NUTRIÇÃO", "ES": "🥗 NUTRICIÓN"},
    "chip_health": {"PT": "🌱 SAÚDE", "ES": "🌱 SALUD"},
    "chip_recipe": {"PT": "🍳 RECEITAS", "ES": "🍳 RECETAS"},
    "no_history": {"PT": "Sem análises no histórico.", "ES": "Sin análisis en el historial."},
    "precision": {"PT": "Precisão", "ES": "Precisión"},
    "lang_section": {"PT": "🌐 IDIOMA DO SISTEMA", "ES": "🌐 IDIOMA DEL SISTEMA"},
    "current_lang": {"PT": "Idioma Atual", "ES": "Idioma Actual"},
    "toggle_lang": {"PT": "Alternar PT / ES", "ES": "Alternar PT / ES"},
    "cam_section": {"PT": "📷 VISÃO E CÂMARA", "ES": "📷 VISIÓN Y CÁMARA"},
    "resolution": {"PT": "Resolução:", "ES": "Resolución:"},
    "threshold": {"PT": "Limiar de Confiança", "ES": "Umbral de Confianza"},
    "report_section": {"PT": "📄 RELATÓRIOS", "ES": "📄 INFORMES"},
    "auto_save": {"PT": "Auto-guardar:", "ES": "Auto-guardar:"},
    "gen_pdf": {"PT": "📄 GERAR RELATÓRIO PDF", "ES": "📄 GENERAR INFORME PDF"},
    "data_section": {"PT": "🗑 DADOS", "ES": "🗑 DATOS"},
    "clear_hist": {"PT": "Limpar Histórico", "ES": "Limpiar Historial"},
    "clear_mem": {"PT": "Limpar Memória do Chat", "ES": "Limpiar Memoria del Chat"},
    "about_section": {"PT": "ℹ️ SOBRE", "ES": "ℹ️ ACERCA DE"},
    "processing": {"PT": "⏳ A processar...", "ES": "⏳ Procesando..."},
    "scan_first": {"PT": "Digitaliza algo primeiro!", "ES": "¡Primero escanea algo!"},
    "info_about": {"PT": "Dá-me info sobre", "ES": "Dame info sobre"},
    "chat_cleared": {"PT": "Chat limpo.", "ES": "Chat limpio."},
    "hist_cleared": {"PT": "Histórico limpo!", "ES": "¡Historial limpio!"},
    "mem_cleared": {"PT": "Memória do chat eliminada!", "ES": "Memoria del chat eliminada!"},
    "scan_first_pdf": {"PT": "Digitaliza algo primeiro!", "ES": "¡Primero escanea algo!"},
    "exported": {"PT": "Relatório exportado:", "ES": "Informe exportado:"},
    "new_scan": {"PT": "↺ NOVO", "ES": "↺ NUEVO"},
    "dev_by": {"PT": "Desenvolvido por:", "ES": "Desarrollado por:"},
    "cam_no": {"PT": "Câmara não detectada.", "ES": "Cámara no detectada."},
    "boot": {"PT": "A INICIALIZAR SISTEMA DE VISÃO...", "ES": "INICIALIZANDO SISTEMA DE VISIÓN..."},
}

from core.system_state import SYSTEM_STATE

def t(key):
    lang = SYSTEM_STATE.get("language", "PT")
    entry = T.get(key, {})
    return entry.get(lang, entry.get("PT", key))
