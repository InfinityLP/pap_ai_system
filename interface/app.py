import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import cv2, threading, time, os, datetime, re, json
from fpdf import FPDF
from core.system_state import SYSTEM_STATE
from vision.predict import load_model, predict_image
from reasoning.smart_response import generate_response

C_BG="#080E12"; C_SIDEBAR="#0F171E"; C_CARD="#121C26"; C_ACCENT="#00F5D4"
C_VIOLET="#8B5CF6"; C_TEXT="#F5F8F8"; C_TEXT_DIM="#94A3B8"; C_BORDER="#1E293B"
C_SUCCESS="#22C55E"; C_WARN="#F59E0B"; C_DANGER="#EF4444"
ctk.set_appearance_mode("dark")

# ═══════════ TRANSLATION SYSTEM ═══════════
T = {
  "dashboard":{"PT":"Dashboard","ES":"Panel"},
  "dashboard_main":{"PT":"DASHBOARD PRINCIPAL","ES":"PANEL PRINCIPAL"},
  "analysis_tab":{"PT":"Análise de Frutas","ES":"Análisis de Frutas"},
  "analysis_title":{"PT":"ANÁLISE DE FRUTAS","ES":"ANÁLISIS DE FRUTAS"},
  "assistant_tab":{"PT":"Assistente IA","ES":"Asistente IA"},
  "assistant_title":{"PT":"ASSISTENTE IA","ES":"ASISTENTE IA"},
  "history_tab":{"PT":"Histórico","ES":"Historial"},
  "history_title":{"PT":"HISTÓRICO DE ANÁLISES","ES":"HISTORIAL DE ANÁLISIS"},
  "config_tab":{"PT":"Configurações","ES":"Configuración"},
  "config_title":{"PT":"CONFIGURAÇÕES DO SISTEMA","ES":"CONFIGURACIÓN DEL SISTEMA"},
  "vision":{"PT":"VISÃO ARTIFICIAL","ES":"VISIÓN ARTIFICIAL"},
  "load_file":{"PT":"📁 CARREGAR FICHEIRO","ES":"📁 CARGAR ARCHIVO"},
  "connect_cam":{"PT":"📷 LIGAR CÂMARA","ES":"📷 CONECTAR CÁMARA"},
  "capture":{"PT":"📸 CAPTURAR","ES":"📸 CAPTURAR"},
  "back":{"PT":"⬅ VOLTAR","ES":"⬅ VOLVER"},
  "top3":{"PT":"TOP 3 RESULTADOS","ES":"TOP 3 RESULTADOS"},
  "quick_stats":{"PT":"📊  RESUMO RÁPIDO","ES":"📊  RESUMEN RÁPIDO"},
  "total_analyses":{"PT":"Total de Análises","ES":"Total de Análisis"},
  "ai_model":{"PT":"Modelo IA","ES":"Modelo IA"},
  "avg_precision":{"PT":"Precisão Média","ES":"Precisión Media"},
  "language_lbl":{"PT":"Idioma","ES":"Idioma"},
  "open_assistant":{"PT":"🤖  ABRIR ASSISTENTE IA","ES":"🤖  ABRIR ASISTENTE IA"},
  "no_analysis":{"PT":"Nenhuma análise realizada.\nVá ao Dashboard para digitalizar.","ES":"No hay análisis.\nVe al Panel para escanear."},
  "go_dashboard":{"PT":"⬅ IR AO DASHBOARD","ES":"⬅ IR AL PANEL"},
  "export_pdf":{"PT":"📄 EXPORTAR PDF","ES":"📄 EXPORTAR PDF"},
  "assistant_header":{"PT":"🤖  ASSISTENTE AETHERFLORA","ES":"🤖  ASISTENTE AETHERFLORA"},
  "clear":{"PT":"🧹 LIMPAR","ES":"🧹 LIMPIAR"},
  "welcome":{"PT":"✨ **AetherFlora Assistente Ativo.** Pergunta-me sobre frutas, nutrição, ciência ou qualquer tema!","ES":"✨ **AetherFlora Asistente Activo.** ¡Pregúntame sobre frutas, nutrición, ciencia o cualquier tema!"},
  "placeholder":{"PT":"Pergunta o que quiseres...","ES":"Pregunta lo que quieras..."},
  "chip_fruits":{"PT":"🍎 FRUTAS","ES":"🍎 FRUTAS"},
  "chip_nutrition":{"PT":"🥗 NUTRIÇÃO","ES":"🥗 NUTRICIÓN"},
  "chip_health":{"PT":"🌱 SAÚDE","ES":"🌱 SALUD"},
  "chip_recipe":{"PT":"🍳 RECEITAS","ES":"🍳 RECETAS"},
  "no_history":{"PT":"Sem análises no histórico.","ES":"Sin análisis en el historial."},
  "precision":{"PT":"Precisão","ES":"Precisión"},
  "lang_section":{"PT":"🌐 IDIOMA DO SISTEMA","ES":"🌐 IDIOMA DEL SISTEMA"},
  "current_lang":{"PT":"Idioma Atual","ES":"Idioma Actual"},
  "toggle_lang":{"PT":"Alternar PT / ES","ES":"Alternar PT / ES"},
  "cam_section":{"PT":"📷 VISÃO E CÂMARA","ES":"📷 VISIÓN Y CÁMARA"},
  "resolution":{"PT":"Resolução:","ES":"Resolución:"},
  "threshold":{"PT":"Limiar de Confiança","ES":"Umbral de Confianza"},
  "report_section":{"PT":"📄 RELATÓRIOS","ES":"📄 INFORMES"},
  "auto_save":{"PT":"Auto-guardar:","ES":"Auto-guardar:"},
  "gen_pdf":{"PT":"📄 GERAR RELATÓRIO PDF","ES":"📄 GENERAR INFORME PDF"},
  "data_section":{"PT":"🗑 DADOS","ES":"🗑 DATOS"},
  "clear_hist":{"PT":"Limpar Histórico","ES":"Limpiar Historial"},
  "clear_mem":{"PT":"Limpar Memória do Chat","ES":"Limpiar Memoria del Chat"},
  "about_section":{"PT":"ℹ️ SOBRE","ES":"ℹ️ ACERCA DE"},
  "processing":{"PT":"⏳ A processar...","ES":"⏳ Procesando..."},
  "scan_first":{"PT":"Digitaliza algo primeiro!","ES":"¡Primero escanea algo!"},
  "info_about":{"PT":"Dá-me info sobre","ES":"Dame info sobre"},
  "chat_cleared":{"PT":"Chat limpo.","ES":"Chat limpio."},
  "hist_cleared":{"PT":"Histórico limpo!","ES":"¡Historial limpio!"},
  "mem_cleared":{"PT":"Memória do chat eliminada!","ES":"Memoria del chat eliminada!"},
  "scan_first_pdf":{"PT":"Digitaliza algo primeiro!","ES":"¡Primero escanea algo!"},
  "exported":{"PT":"Relatório exportado:","ES":"Informe exportado:"},
  "new_scan":{"PT":"↺ NOVO","ES":"↺ NUEVO"},
  "dev_by":{"PT":"Desenvolvido por:","ES":"Desarrollado por:"},
  "cam_no":{"PT":"Câmara não detectada.","ES":"Cámara no detectada."},
  "boot":{"PT":"A INICIALIZAR SISTEMA DE VISÃO...","ES":"INICIALIZANDO SISTEMA DE VISIÓN..."},
}

def t(key):
    lang = SYSTEM_STATE.get("language","PT")
    entry = T.get(key, {})
    return entry.get(lang, entry.get("PT", key))

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.app_name = "AetherFlora AI"
        self.author = "Gilberto Alejandro Otaño González"
        self.title(f"{self.app_name} - Pro Intelligence Dashboard")
        self.geometry("1100x900"); self.minsize(1050, 800); self.configure(fg_color=C_BG)
        self.model=None; self.classes=None; self.cap=None; self.is_camera_on=False
        self.current_tab="dashboard"; self.history_items=[]; self.last_preds=None
        self.loaded_image_path=None; self.loaded_ctk_image=None
        self.chat_messages=[]; self.confidence_threshold=50
        self.auto_save_reports=False; self.camera_resolution="640x480"
        self.grid_columnconfigure(1, weight=1); self.grid_rowconfigure(0, weight=1)
        self._show_splash()
        threading.Thread(target=self._init_backend, daemon=True).start()

    def _init_backend(self):
        self.model, self.classes = load_model(); time.sleep(1)
        self.after(0, self._setup_ui)

    def _show_splash(self):
        self.splash = ctk.CTkFrame(self, fg_color=C_BG)
        self.splash.place(relx=0, rely=0, relwidth=1, relheight=1)
        c = ctk.CTkFrame(self.splash, fg_color="transparent"); c.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(c, text="🌿", font=ctk.CTkFont(size=60)).pack()
        ctk.CTkLabel(c, text="AETHERFLORA", font=ctk.CTkFont("Orbitron",34,"bold"), text_color=C_ACCENT).pack(pady=10)
        pb=ctk.CTkProgressBar(c, width=320, height=4, progress_color=C_ACCENT); pb.pack(pady=20); pb.start()
        ctk.CTkLabel(c, text=t("boot"), font=ctk.CTkFont(size=11), text_color=C_TEXT_DIM).pack()

    def _setup_ui(self):
        self.splash.destroy()
        self._sidebar_frame = ctk.CTkFrame(self, width=250, fg_color=C_SIDEBAR, corner_radius=0)
        self._sidebar_frame.grid(row=0, column=0, sticky="nsew"); self._sidebar_frame.grid_propagate(False)
        self._populate_sidebar()
        self.wrapper = ctk.CTkFrame(self, fg_color="transparent")
        self.wrapper.grid(row=0, column=1, sticky="nsew", padx=30, pady=(30,55))
        self.wrapper.grid_columnconfigure(0, weight=1); self.wrapper.grid_rowconfigure(1, weight=1)
        self.hdr = self._build_header()
        self.hdr.grid(row=0, column=0, sticky="ew", pady=(0,20))
        self.tab_container = ctk.CTkFrame(self.wrapper, fg_color="transparent")
        self.tab_container.grid(row=1, column=0, sticky="nsew")
        self.tab_container.grid_columnconfigure(0, weight=1); self.tab_container.grid_rowconfigure(0, weight=1)
        self.switch_tab("dashboard")

    def _populate_sidebar(self):
        f = self._sidebar_frame
        for w in f.winfo_children(): w.destroy()
        brand = ctk.CTkFrame(f, fg_color="transparent"); brand.pack(pady=50, padx=20, fill="x")
        lb = ctk.CTkFrame(brand, width=45, height=45, corner_radius=12, fg_color=C_BG, border_width=2, border_color=C_ACCENT)
        lb.pack(side="left"); lb.pack_propagate(False)
        ctk.CTkLabel(lb, text="🌿", font=ctk.CTkFont(size=20)).place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(brand, text="AetherFlora", font=ctk.CTkFont("Orbitron",16,"bold"), text_color=C_ACCENT).pack(side="left", padx=12)
        self.nav_btns = {}
        nav = [("dashboard","dashboard","🏠"),("analysis_tab","analysis","🔬"),("assistant_tab","assistant","🤖"),("history_tab","history","📂"),("config_tab","config","⚙️")]
        for tkey,key,icon in nav:
            btn = ctk.CTkButton(f, text=f"{icon}  {t(tkey)}", height=48, anchor="w", corner_radius=15,
                fg_color=C_ACCENT if key==self.current_tab else "transparent",
                text_color=C_BG if key==self.current_tab else C_TEXT, hover_color=C_CARD,
                font=ctk.CTkFont(size=14, weight="bold"), command=lambda k=key: self.switch_tab(k))
            btn.pack(pady=5, padx=15, fill="x"); self.nav_btns[key] = btn
        # Status bar
        status = ctk.CTkFrame(f, fg_color=C_CARD, corner_radius=15, height=50)
        status.pack(fill="x", padx=15, pady=(20,0)); status.pack_propagate(False)
        model_txt = "✅ MobileNetV2" if self.model else "⏳ Loading..."
        ctk.CTkLabel(status, text=f"Motor IA: {model_txt}", font=ctk.CTkFont(size=10), text_color=C_TEXT_DIM).place(relx=0.5, rely=0.5, anchor="center")
        # Author
        ctk.CTkButton(f, text=f"{t('dev_by')}\n{self.author[:17]}...", fg_color=C_CARD, corner_radius=20, height=80,
            text_color=C_ACCENT, font=ctk.CTkFont(size=11, weight="bold"), hover_color="#1A252E",
            command=self._show_author).pack(side="bottom", fill="x", padx=20, pady=40)

    def _build_header(self):
        f = ctk.CTkFrame(self.wrapper, fg_color="transparent"); f.grid_columnconfigure(0, weight=1)
        self.hdr_title = ctk.CTkLabel(f, text="DASHBOARD", font=ctk.CTkFont("Orbitron",24,"bold"), text_color=C_TEXT)
        self.hdr_title.grid(row=0, column=0, sticky="w")
        self.hdr_date = ctk.CTkLabel(f, text=datetime.datetime.now().strftime("%d/%m/%Y"), font=ctk.CTkFont(size=12), text_color=C_TEXT_DIM)
        self.hdr_date.grid(row=1, column=0, sticky="w")
        pill = ctk.CTkFrame(f, fg_color=C_SIDEBAR, corner_radius=20, width=110, height=45, border_width=1, border_color=C_BORDER)
        pill.grid(row=0, column=1, rowspan=2, sticky="e"); pill.grid_propagate(False)
        l = SYSTEM_STATE.get("language","PT")
        self.btn_lang = ctk.CTkButton(pill, text=f"{'PT' if l=='PT' else 'ES'} ●", width=90, height=35, fg_color="transparent",
            text_color=C_ACCENT, font=ctk.CTkFont(size=13, weight="bold"), command=self._toggle_lang)
        self.btn_lang.place(relx=0.5, rely=0.5, anchor="center")
        return f

    def switch_tab(self, key):
        if self.current_tab=="dashboard" and key!="dashboard" and self.is_camera_on:
            self._stop_cam_silent()
        self.current_tab = key
        for k, btn in self.nav_btns.items():
            btn.configure(fg_color=C_ACCENT if k==key else "transparent", text_color=C_BG if k==key else C_TEXT)
        for w in self.tab_container.winfo_children(): w.destroy()
        {"dashboard":self._tab_dash,"analysis":self._tab_analysis,"assistant":self._tab_assist,
         "history":self._tab_hist,"config":self._tab_config}.get(key, self._tab_dash)()

    # ═══════════════ TOAST ═══════════════
    def _toast(self, msg, color=C_ACCENT):
        toast = ctk.CTkFrame(self, fg_color=color, corner_radius=12, height=40)
        toast.place(relx=0.5, rely=0.05, anchor="center")
        ctk.CTkLabel(toast, text=f"  {msg}  ", text_color=C_BG if color==C_ACCENT else "white", font=ctk.CTkFont(size=12, weight="bold")).pack(padx=15, pady=8)
        self.after(2500, toast.destroy)

    # ═══════════════ DASHBOARD ═══════════════
    def _tab_dash(self):
        self.hdr_title.configure(text=t("dashboard_main"))
        scroll = ctk.CTkScrollableFrame(self.tab_container, fg_color="transparent")
        scroll.pack(fill="both", expand=True); scroll.grid_columnconfigure((0,1), weight=1)
        # Vision card
        v = ctk.CTkFrame(scroll, fg_color=C_CARD, corner_radius=25, border_width=1, border_color=C_BORDER)
        v.grid(row=0, column=0, sticky="nsew", padx=(0,10), pady=10)
        v.grid_columnconfigure(0, weight=1); v.grid_rowconfigure(1, weight=1)
        vh = ctk.CTkFrame(v, fg_color="transparent"); vh.grid(row=0, column=0, sticky="ew", padx=25, pady=20)
        ctk.CTkLabel(vh, text=t("vision"), font=ctk.CTkFont("Orbitron",14,"bold"), text_color=C_ACCENT).pack(side="left")
        self.cam_badge = ctk.CTkFrame(vh, fg_color="#B33939", corner_radius=10, height=22); self.cam_badge.pack(side="right")
        self.curr_cam_lbl = ctk.CTkLabel(self.cam_badge, text="CAM OFF", text_color="white", font=ctk.CTkFont(size=10, weight="bold"), padx=10); self.curr_cam_lbl.pack()
        self.monitor = ctk.CTkFrame(v, fg_color=C_BG, corner_radius=20, height=300)
        self.monitor.grid(row=1, column=0, sticky="nsew", padx=25, pady=(0,10))
        self.img_lbl = ctk.CTkLabel(self.monitor, text=""); self.img_lbl.place(relx=0.5, rely=0.5, anchor="center")
        if self.loaded_ctk_image:
            self.img_lbl.configure(image=self.loaded_ctk_image)
            bf = ctk.CTkFrame(self.monitor, fg_color="transparent"); bf.place(relx=0.5, rely=0.92, anchor="center")
            ctk.CTkButton(bf, text=t("new_scan"), width=110, height=30, corner_radius=10, fg_color=C_SIDEBAR, border_width=1, border_color=C_ACCENT, text_color=C_ACCENT, font=ctk.CTkFont(size=11,weight="bold"), command=self._reset_vision).pack(side="left", padx=4)
        else:
            self.monitor_overlay = ctk.CTkFrame(self.monitor, fg_color="transparent")
            self.monitor_overlay.place(relx=0.5, rely=0.5, anchor="center")
            ctk.CTkButton(self.monitor_overlay, text=t("load_file"), width=200, height=50, corner_radius=15, fg_color=C_ACCENT, text_color=C_BG, font=ctk.CTkFont(weight="bold"), command=self._load_image).pack(pady=8)
            ctk.CTkButton(self.monitor_overlay, text=t("connect_cam"), width=200, height=50, corner_radius=15, fg_color="transparent", border_width=2, border_color=C_ACCENT, text_color=C_ACCENT, font=ctk.CTkFont(weight="bold"), command=self._toggle_camera).pack(pady=8)
        self.cam_controls = ctk.CTkFrame(v, fg_color="transparent")
        cb = ctk.CTkFrame(self.cam_controls, fg_color="transparent"); cb.pack()
        ctk.CTkButton(cb, text=t("capture"), width=130, height=38, corner_radius=20, fg_color=C_ACCENT, text_color=C_BG, font=ctk.CTkFont(weight="bold"), command=self._snap_scan).pack(side="left", padx=4)
        ctk.CTkButton(cb, text=t("back"), width=100, height=38, corner_radius=20, fg_color=C_DANGER, text_color="white", font=ctk.CTkFont(weight="bold"), command=self._stop_camera).pack(side="left", padx=4)
        self.dash_res = self._build_top3(v); self.dash_res.grid(row=2, column=0, sticky="ew", padx=25, pady=(5,25))
        if self.last_preds: self._fill_top3(self.last_preds)
        # Stats card
        s = ctk.CTkFrame(scroll, fg_color=C_CARD, corner_radius=25, border_width=1, border_color=C_BORDER)
        s.grid(row=0, column=1, sticky="nsew", padx=(10,0), pady=10)
        ctk.CTkLabel(s, text=t("quick_stats"), font=ctk.CTkFont("Orbitron",14,"bold"), text_color=C_ACCENT).pack(padx=25, pady=20, anchor="w")
        for label_key, val, color in [(("total_analyses"),str(len(self.history_items)),C_ACCENT),(("ai_model"),"MobileNetV2",C_VIOLET),(("avg_precision"),self._avg(),C_SUCCESS),(("language_lbl"),SYSTEM_STATE.get("language","PT"),C_WARN)]:
            bx = ctk.CTkFrame(s, fg_color=C_BG, corner_radius=15, height=60); bx.pack(fill="x", padx=25, pady=4); bx.pack_propagate(False)
            ctk.CTkLabel(bx, text=t(label_key), font=ctk.CTkFont(size=12), text_color=C_TEXT_DIM).place(x=15, rely=0.5, anchor="w")
            ctk.CTkLabel(bx, text=val, font=ctk.CTkFont(size=15, weight="bold"), text_color=color).place(relx=0.88, rely=0.5, anchor="e")
        ctk.CTkButton(s, text=t("open_assistant"), height=55, corner_radius=18, fg_color=C_VIOLET, text_color="white", font=ctk.CTkFont(size=14, weight="bold"), hover_color="#7C3AED", command=lambda: self.switch_tab("assistant")).pack(fill="x", padx=25, pady=(20,25))

    def _avg(self):
        if not self.history_items: return "N/A"
        vals = [int(h[1].replace("%","")) for h in self.history_items if "%" in str(h[1])]
        return f"{sum(vals)//len(vals)}%" if vals else "N/A"

    def _build_top3(self, parent):
        f = ctk.CTkFrame(parent, fg_color="transparent"); f.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(f, text=t("top3"), font=ctk.CTkFont(size=12, weight="bold"), text_color=C_ACCENT).grid(row=0, column=0, sticky="w", pady=(0,6))
        self.dash_bars = []; medals=["🥇","🥈","🥉"]
        for i in range(3):
            r = ctk.CTkFrame(f, fg_color="transparent"); r.grid(row=i+1, column=0, columnspan=2, sticky="ew", pady=2); r.grid_columnconfigure(0, weight=1)
            nl = ctk.CTkLabel(r, text=f"{medals[i]} Top {i+1}: ---", font=ctk.CTkFont(size=12, weight="bold"), text_color=C_TEXT); nl.grid(row=0, column=0, sticky="w")
            pl = ctk.CTkLabel(r, text="0%", font=ctk.CTkFont(size=11, weight="bold"), text_color=C_ACCENT); pl.grid(row=0, column=1, sticky="e")
            pb = ctk.CTkProgressBar(r, height=6, progress_color=C_ACCENT, fg_color=C_BORDER); pb.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(2,0)); pb.set(0)
            self.dash_bars.append((nl,pl,pb))
        return f

    def _fill_top3(self, preds):
        medals=["🥇","🥈","🥉"]
        for i in range(min(3, len(preds))):
            self.dash_bars[i][0].configure(text=f"{medals[i]} {preds[i][0]}")
            self.dash_bars[i][1].configure(text=f"{int(preds[i][1]*100)}%"); self.dash_bars[i][2].set(preds[i][1])

    # ═══════════════ ANALYSIS ═══════════════
    def _tab_analysis(self):
        self.hdr_title.configure(text=t("analysis_title"))
        c = ctk.CTkFrame(self.tab_container, fg_color=C_CARD, corner_radius=25, border_width=1, border_color=C_BORDER)
        c.pack(fill="both", expand=True, padx=10, pady=10)
        if not self.last_preds:
            e = ctk.CTkFrame(c, fg_color="transparent"); e.place(relx=0.5, rely=0.5, anchor="center")
            ctk.CTkLabel(e, text="🔬", font=ctk.CTkFont(size=50)).pack()
            ctk.CTkLabel(e, text=t("no_analysis"), font=ctk.CTkFont(size=14), text_color=C_TEXT_DIM, justify="center").pack(pady=15)
            ctk.CTkButton(e, text=t("go_dashboard"), width=180, height=40, corner_radius=15, fg_color=C_ACCENT, text_color=C_BG, font=ctk.CTkFont(weight="bold"), command=lambda: self.switch_tab("dashboard")).pack()
            return
        ctk.CTkLabel(c, text=f"🔬  {self.last_preds[0][0].upper()}", font=ctk.CTkFont("Orbitron",18,"bold"), text_color=C_ACCENT).pack(pady=(30,20))
        grid = ctk.CTkFrame(c, fg_color="transparent"); grid.pack(pady=10, padx=40, fill="x"); grid.grid_columnconfigure((0,1,2), weight=1)
        medals=["🥇","🥈","🥉"]; colors=[C_ACCENT,C_VIOLET,C_WARN]
        for i,(name,score) in enumerate(self.last_preds[:3]):
            bx = ctk.CTkFrame(grid, fg_color=C_BG, corner_radius=20, height=150); bx.grid(row=0, column=i, padx=10, sticky="nsew"); bx.pack_propagate(False)
            ctk.CTkLabel(bx, text=medals[i], font=ctk.CTkFont(size=36)).pack(pady=(20,5))
            ctk.CTkLabel(bx, text=name, font=ctk.CTkFont(size=14, weight="bold"), text_color=C_TEXT).pack()
            ctk.CTkLabel(bx, text=f"{int(score*100)}%", font=ctk.CTkFont(size=22, weight="bold"), text_color=colors[i]).pack(pady=5)
        act = ctk.CTkFrame(c, fg_color="transparent"); act.pack(pady=25)
        ctk.CTkButton(act, text=t("export_pdf"), width=180, height=45, corner_radius=20, fg_color=C_VIOLET, font=ctk.CTkFont(weight="bold"), command=self._export_pdf).pack(side="left", padx=10)
        ctk.CTkButton(act, text=t("back"), width=140, height=45, corner_radius=20, fg_color=C_SIDEBAR, border_width=1, border_color=C_ACCENT, text_color=C_ACCENT, font=ctk.CTkFont(weight="bold"), command=lambda: self.switch_tab("dashboard")).pack(side="left", padx=10)

    # ═══════════════ ASSISTANT ═══════════════
    def _tab_assist(self):
        self.hdr_title.configure(text=t("assistant_title"))
        c = ctk.CTkFrame(self.tab_container, fg_color=C_SIDEBAR, corner_radius=25, border_width=1, border_color=C_BORDER)
        c.pack(fill="both", expand=True, padx=10, pady=10)
        c.grid_columnconfigure(0, weight=1); c.grid_rowconfigure(1, weight=1)
        ch = ctk.CTkFrame(c, fg_color="transparent"); ch.grid(row=0, column=0, sticky="ew", padx=25, pady=20)
        ctk.CTkLabel(ch, text=t("assistant_header"), font=ctk.CTkFont("Orbitron",14,"bold"), text_color=C_ACCENT).pack(side="left")
        ctk.CTkButton(ch, text=t("clear"), width=80, height=24, corner_radius=8, fg_color="transparent", border_width=1, border_color=C_VIOLET, text_color=C_VIOLET, font=ctk.CTkFont(size=10, weight="bold"), command=self._flush_chat).pack(side="right")
        self.chat_view = ctk.CTkScrollableFrame(c, fg_color="transparent")
        self.chat_view.grid(row=1, column=0, sticky="nsew", padx=10); self.chat_view.grid_columnconfigure(0, weight=1)
        if self.chat_messages:
            for sender, text in self.chat_messages:
                if sender=="bot": self._render_bot(text)
                else: self._render_user(text)
        else:
            w = t("welcome"); self._render_bot(w); self.chat_messages.append(("bot", w))
        inp = ctk.CTkFrame(c, fg_color="transparent"); inp.grid(row=2, column=0, sticky="ew", padx=20, pady=(10,20)); inp.grid_columnconfigure(0, weight=1)
        chips_f = ctk.CTkFrame(inp, fg_color="transparent"); chips_f.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0,8))
        for tkey, tag in [("chip_fruits","frutas"),("chip_nutrition","nutricao"),("chip_health","saude"),("chip_recipe","receitas")]:
            ctk.CTkButton(chips_f, text=t(tkey), height=28, corner_radius=14, fg_color=C_BG, border_width=1, border_color=C_BORDER, text_color=C_TEXT_DIM, font=ctk.CTkFont(size=9, weight="bold"), command=lambda tg=tag: self._chip_ask(tg)).pack(side="left", padx=4)
        bar = ctk.CTkFrame(inp, fg_color=C_CARD, corner_radius=25, height=55, border_width=1, border_color=C_BORDER)
        bar.grid(row=1, column=0, sticky="ew"); bar.pack_propagate(False)
        self.chat_ent = ctk.CTkEntry(bar, placeholder_text=t("placeholder"), fg_color="transparent", border_width=0, font=ctk.CTkFont(size=14))
        self.chat_ent.pack(side="left", padx=20, fill="x", expand=True)
        self.chat_ent.bind("<Return>", lambda e: self._send_msg())
        self.chat_btn = ctk.CTkButton(inp, text="➤", width=55, height=55, corner_radius=18, fg_color=C_ACCENT, text_color=C_BG, font=ctk.CTkFont(size=24, weight="bold"), command=self._send_msg)
        self.chat_btn.grid(row=1, column=1, padx=(10,0))

    # ═══════════════ HISTORY ═══════════════
    def _tab_hist(self):
        self.hdr_title.configure(text=t("history_title"))
        c = ctk.CTkScrollableFrame(self.tab_container, fg_color=C_CARD, corner_radius=25, border_width=1, border_color=C_BORDER)
        c.pack(fill="both", expand=True, padx=10, pady=10)
        if not self.history_items:
            e = ctk.CTkFrame(c, fg_color="transparent"); e.pack(pady=60)
            ctk.CTkLabel(e, text="📂", font=ctk.CTkFont(size=40)).pack()
            ctk.CTkLabel(e, text=t("no_history"), font=ctk.CTkFont(size=14), text_color=C_TEXT_DIM).pack(pady=10)
            return
        for name,score,tm in self.history_items:
            f = ctk.CTkFrame(c, fg_color=C_BG, corner_radius=15, height=70); f.pack(fill="x", pady=5, padx=20); f.grid_propagate(False)
            ctk.CTkLabel(f, text=f"🔬 {name}", font=ctk.CTkFont(size=14, weight="bold"), text_color=C_ACCENT).place(x=20, rely=0.5, anchor="w")
            ctk.CTkLabel(f, text=f"{t('precision')}: {score}", font=ctk.CTkFont(size=13), text_color=C_TEXT).place(relx=0.5, rely=0.5, anchor="center")
            ctk.CTkLabel(f, text=tm, font=ctk.CTkFont(size=11), text_color=C_TEXT_DIM).place(relx=0.9, rely=0.5, anchor="e")

    # ═══════════════ CONFIG ═══════════════
    def _tab_config(self):
        self.hdr_title.configure(text=t("config_title"))
        scroll = ctk.CTkScrollableFrame(self.tab_container, fg_color=C_CARD, corner_radius=25, border_width=1, border_color=C_BORDER)
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        m = ctk.CTkFrame(scroll, fg_color="transparent"); m.pack(pady=30, padx=40, fill="both")
        self._sec(m, t("lang_section"))
        lf = ctk.CTkFrame(m, fg_color=C_BG, corner_radius=15); lf.pack(fill="x", pady=(5,15))
        ctk.CTkLabel(lf, text=f"{t('current_lang')}: {SYSTEM_STATE.get('language','PT')}", font=ctk.CTkFont(size=13), text_color=C_TEXT).pack(side="left", padx=20, pady=15)
        ctk.CTkButton(lf, text=t("toggle_lang"), width=150, height=35, fg_color=C_ACCENT, text_color=C_BG, font=ctk.CTkFont(weight="bold"), command=self._toggle_lang).pack(side="right", padx=20, pady=15)
        self._sec(m, t("cam_section"))
        cf = ctk.CTkFrame(m, fg_color=C_BG, corner_radius=15); cf.pack(fill="x", pady=(5,8))
        ctk.CTkLabel(cf, text=t("resolution"), font=ctk.CTkFont(size=13), text_color=C_TEXT).pack(side="left", padx=20, pady=15)
        om = ctk.CTkOptionMenu(cf, values=["640x480","1280x720","1920x1080"], fg_color=C_SIDEBAR, button_color=C_ACCENT, command=lambda v: setattr(self,'camera_resolution',v))
        om.set(self.camera_resolution); om.pack(side="right", padx=20, pady=15)
        tf = ctk.CTkFrame(m, fg_color=C_BG, corner_radius=15); tf.pack(fill="x", pady=(5,15))
        self._thr_lbl = ctk.CTkLabel(tf, text=f"{t('threshold')}: {self.confidence_threshold}%", font=ctk.CTkFont(size=13), text_color=C_TEXT)
        self._thr_lbl.pack(side="left", padx=20, pady=15)
        sl = ctk.CTkSlider(tf, from_=10, to=95, number_of_steps=17, progress_color=C_ACCENT, button_color=C_ACCENT, command=self._set_thr)
        sl.set(self.confidence_threshold); sl.pack(side="right", padx=20, pady=15)
        self._sec(m, t("report_section"))
        rf = ctk.CTkFrame(m, fg_color=C_BG, corner_radius=15); rf.pack(fill="x", pady=(5,8))
        ctk.CTkLabel(rf, text=t("auto_save"), font=ctk.CTkFont(size=13), text_color=C_TEXT).pack(side="left", padx=20, pady=15)
        ctk.CTkSwitch(rf, text="", progress_color=C_ACCENT, command=lambda: setattr(self,'auto_save_reports', not self.auto_save_reports)).pack(side="right", padx=20, pady=15)
        ctk.CTkButton(m, text=t("gen_pdf"), height=42, fg_color=C_VIOLET, font=ctk.CTkFont(weight="bold"), command=self._export_pdf).pack(fill="x", pady=(5,15))
        self._sec(m, t("data_section"))
        ctk.CTkButton(m, text=t("clear_hist"), height=38, fg_color=C_DANGER, font=ctk.CTkFont(weight="bold"), command=self._clear_hist).pack(fill="x", pady=(5,8))
        ctk.CTkButton(m, text=t("clear_mem"), height=38, fg_color=C_DANGER, font=ctk.CTkFont(weight="bold"), command=self._clear_mem).pack(fill="x", pady=(5,15))
        self._sec(m, t("about_section"))
        af = ctk.CTkFrame(m, fg_color=C_BG, corner_radius=15); af.pack(fill="x", pady=(5,20))
        ctk.CTkLabel(af, text=f"{self.app_name} v4.0 PRO\nModelo: MobileNetV2 (PyTorch)\nIA Chat: GPT-4o-mini (DuckDuckGo)\nAutor: {self.author}\n© Portugal, 2026", font=ctk.CTkFont(size=12), text_color=C_TEXT_DIM, justify="left").pack(padx=20, pady=15, anchor="w")

    def _sec(self, p, title): ctk.CTkLabel(p, text=title, font=ctk.CTkFont(size=14, weight="bold"), text_color=C_ACCENT).pack(anchor="w", pady=(15,5))
    def _set_thr(self, v):
        self.confidence_threshold=int(v)
        if hasattr(self,'_thr_lbl') and self._thr_lbl.winfo_exists(): self._thr_lbl.configure(text=f"{t('threshold')}: {int(v)}%")

    def _clear_hist(self):
        self.history_items.clear(); self.last_preds=None; self.loaded_image_path=None; self.loaded_ctk_image=None
        self._toast(t("hist_cleared"))
    def _clear_mem(self):
        mf="data/chat_memory.json"
        if os.path.exists(mf):
            with open(mf,"w",encoding="utf-8") as f: json.dump({},f)
        self.chat_messages.clear(); self._toast(t("mem_cleared"))

    # ═══════════════ CHAT ═══════════════
    def _chip_ask(self, tag):
        im = SYSTEM_STATE.get("last_image")
        if not im: self._add_bot(t("scan_first")); return
        q = f"{t('info_about')} {tag} de {im}"
        self._add_user(q); self._ai_proc(q)

    def _send_msg(self):
        m = self.chat_ent.get().strip()
        if not m: return
        self.chat_ent.delete(0,'end'); self._add_user(m); self._ai_proc(m)

    def _ai_proc(self, m):
        self.chat_btn.configure(state="disabled")
        proc_text = t("processing")
        lbl = self._render_bot(proc_text, thinking=True)
        self.chat_messages.append(("bot", proc_text))
        self._thinking_ref = lbl
        threading.Thread(target=self._bot_work, args=(m,), daemon=True).start()

    def _bot_work(self, m):
        ans = generate_response(m)
        proc_text = t("processing")
        def update():
            if hasattr(self,'_thinking_ref') and self._thinking_ref and self._thinking_ref.winfo_exists():
                self._thinking_ref.configure(text=ans, text_color=C_TEXT)
            for i in range(len(self.chat_messages)-1,-1,-1):
                if self.chat_messages[i][1] == proc_text:
                    self.chat_messages[i] = ("bot", ans); break
            if hasattr(self,'chat_btn') and self.chat_btn.winfo_exists(): self.chat_btn.configure(state="normal")
        self.after(0, update)

    def _add_bot(self, text): self.chat_messages.append(("bot", text)); self._render_bot(text)
    def _add_user(self, text): self.chat_messages.append(("user", text)); self._render_user(text)

    def _render_bot(self, text, thinking=False):
        if not hasattr(self,'chat_view') or not self.chat_view.winfo_exists(): return None
        f = ctk.CTkFrame(self.chat_view, fg_color="transparent"); f.pack(fill="x", pady=8)
        ic = ctk.CTkFrame(f, width=32, height=32, corner_radius=16, fg_color=C_CARD, border_width=1, border_color=C_ACCENT)
        ic.pack(side="left", anchor="nw", padx=(0,8)); ic.grid_propagate(False)
        ctk.CTkLabel(ic, text="🤖", font=ctk.CTkFont(size=12)).place(relx=0.5, rely=0.5, anchor="center")
        bg = ctk.CTkFrame(f, fg_color=C_CARD, corner_radius=18, border_width=1, border_color=C_BORDER)
        bg.pack(side="left", fill="x", expand=True)
        lbl = ctk.CTkLabel(bg, text=text, text_color=C_ACCENT if thinking else C_TEXT, wraplength=550, justify="left", font=ctk.CTkFont(size=13))
        lbl.pack(padx=14, pady=10)
        ts = ctk.CTkLabel(bg, text=datetime.datetime.now().strftime("%H:%M"), font=ctk.CTkFont(size=9), text_color=C_TEXT_DIM)
        ts.pack(anchor="e", padx=14, pady=(0,6))
        self.after(50, lambda: self.chat_view._parent_canvas.yview_moveto(1.0))
        return lbl

    def _render_user(self, text):
        if not hasattr(self,'chat_view') or not self.chat_view.winfo_exists(): return
        f = ctk.CTkFrame(self.chat_view, fg_color="transparent"); f.pack(fill="x", pady=8)
        bg = ctk.CTkFrame(f, fg_color=C_BORDER, corner_radius=18); bg.pack(side="right")
        ctk.CTkLabel(bg, text=text, text_color=C_TEXT, wraplength=550, justify="right", font=ctk.CTkFont(size=13)).pack(padx=14, pady=10)
        ctk.CTkLabel(bg, text=datetime.datetime.now().strftime("%H:%M"), font=ctk.CTkFont(size=9), text_color=C_TEXT_DIM).pack(anchor="e", padx=14, pady=(0,6))
        self.after(50, lambda: self.chat_view._parent_canvas.yview_moveto(1.0))

    def _flush_chat(self):
        self.chat_messages.clear()
        for w in self.chat_view.winfo_children(): w.destroy()
        self._add_bot(t("chat_cleared"))

    # ═══════════════ VISION ═══════════════
    def _load_image(self):
        p = filedialog.askopenfilename(filetypes=[("Images","*.png *.jpg *.jpeg *.bmp *.webp")])
        if p: self._run_scan(p)

    def _toggle_camera(self):
        if not self.is_camera_on:
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened(): self._toast(t("cam_no"), C_DANGER); return
            self.is_camera_on = True
            if hasattr(self,'monitor_overlay'): self.monitor_overlay.place_forget()
            self.cam_controls.grid(row=3, column=0, sticky="ew", padx=25, pady=(5,15))
            self.cam_badge.configure(fg_color=C_ACCENT); self.curr_cam_lbl.configure(text="LIVE", text_color=C_BG)
            self._cam_tick()
        else: self._stop_camera()

    def _stop_camera(self):
        self.is_camera_on=False
        if self.cap: self.cap.release(); self.cap=None
        if hasattr(self,'cam_badge') and self.cam_badge.winfo_exists(): self.cam_badge.configure(fg_color="#B33939")
        if hasattr(self,'curr_cam_lbl') and self.curr_cam_lbl.winfo_exists(): self.curr_cam_lbl.configure(text="CAM OFF", text_color="white")
        try: self.cam_controls.grid_forget()
        except: pass
        if hasattr(self,'monitor_overlay') and self.monitor_overlay.winfo_exists(): self.monitor_overlay.place(relx=0.5, rely=0.5, anchor="center")
        if hasattr(self,'img_lbl') and self.img_lbl.winfo_exists(): self.img_lbl.configure(image="")

    def _stop_cam_silent(self):
        self.is_camera_on=False
        if self.cap: self.cap.release(); self.cap=None

    def _cam_tick(self):
        if self.is_camera_on and self.cap and self.cap.isOpened():
            ret, frame = self.cap.read()
            if ret:
                img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                if hasattr(self,'img_lbl') and self.img_lbl.winfo_exists():
                    self.img_lbl.configure(image=ctk.CTkImage(img, size=(640,480)))
            self.after(20, self._cam_tick)

    def _snap_scan(self):
        if not self.cap: return
        ret, frame = self.cap.read()
        if ret:
            os.makedirs("data", exist_ok=True); p="data/last_snap.png"
            cv2.imwrite(p, frame); self._stop_camera(); self._run_scan(p)

    def _run_scan(self, p):
        if hasattr(self,'monitor_overlay') and self.monitor_overlay.winfo_exists(): self.monitor_overlay.place_forget()
        img = Image.open(p); ctkimg = ctk.CTkImage(img, size=(640,480))
        self.loaded_image_path=p; self.loaded_ctk_image=ctkimg
        self.img_lbl.configure(image=ctkimg)
        laser = ctk.CTkFrame(self.monitor, height=3, fg_color=C_ACCENT); laser.place(relx=0.1, rely=0.2, relwidth=0.8)
        def anim(y):
            if y<0.85: laser.place(rely=y); self.after(20, lambda: anim(y+0.05))
            else:
                laser.place_forget()
                bf = ctk.CTkFrame(self.monitor, fg_color="transparent"); bf.place(relx=0.5, rely=0.92, anchor="center")
                ctk.CTkButton(bf, text=t("new_scan"), width=110, height=30, corner_radius=10, fg_color=C_SIDEBAR, border_width=1, border_color=C_ACCENT, text_color=C_ACCENT, font=ctk.CTkFont(size=11,weight="bold"), command=self._reset_vision).pack(side="left", padx=4)
        anim(0.2)
        threading.Thread(target=self._vision_work, args=(p,), daemon=True).start()

    def _vision_work(self, p):
        preds = predict_image(self.model, self.classes, p)
        self.last_preds=preds; SYSTEM_STATE["last_image"]=preds[0][0]
        self.after(0, self._fill_top3, preds)
        self.history_items.insert(0, (preds[0][0], f"{int(preds[0][1]*100)}%", datetime.datetime.now().strftime("%H:%M")))
        msg = f"🔬 Top 3: **{preds[0][0]}** ({int(preds[0][1]*100)}%)"
        if len(preds)>1: msg += f", {preds[1][0]} ({int(preds[1][1]*100)}%)"
        if len(preds)>2: msg += f", {preds[2][0]} ({int(preds[2][1]*100)}%)"
        self.chat_messages.append(("bot", msg))

    def _reset_vision(self):
        self.loaded_image_path=None; self.loaded_ctk_image=None; self.last_preds=None
        self.switch_tab("dashboard")

    # ═══════════════ LANGUAGE ═══════════════
    def _toggle_lang(self):
        SYSTEM_STATE["language"] = "ES" if SYSTEM_STATE["language"]=="PT" else "PT"
        l = SYSTEM_STATE["language"]
        self.btn_lang.configure(text=f"{l} ●")
        self._populate_sidebar()  # Rebuild sidebar with new language
        self.switch_tab(self.current_tab)

    # ═══════════════ AUTHOR ═══════════════
    def _show_author(self):
        pop = ctk.CTkToplevel(self); pop.title("Info"); pop.geometry("450x530"); pop.configure(fg_color=C_BG); pop.attributes("-topmost", True)
        inner = ctk.CTkFrame(pop, fg_color=C_CARD, corner_radius=25, border_width=1, border_color=C_ACCENT)
        inner.pack(padx=20, pady=20, fill="both", expand=True)
        ctk.CTkLabel(inner, text="🌿", font=ctk.CTkFont(size=50)).pack(pady=(30,10))
        ctk.CTkLabel(inner, text=self.app_name, font=ctk.CTkFont("Orbitron",22,"bold"), text_color=C_ACCENT).pack()
        ctk.CTkLabel(inner, text=f"EQUIPA DE DESENVOLVIMENTO\n\nEngenheiro de IA:\n{self.author}\n\nAetherFlora utiliza redes neurais\npara identificar frutas (Top 3)\ne possui assistente IA completo.\n\nSISTEMA: V4.0 Stable\nLOCAL: Portugal, 2026", font=ctk.CTkFont(size=12), text_color=C_TEXT, justify="center").pack(pady=20)
        ctk.CTkButton(inner, text="FECHAR", width=150, fg_color=C_ACCENT, text_color=C_BG, font=ctk.CTkFont(weight="bold"), command=pop.destroy).pack(side="bottom", pady=30)

    # ═══════════════ PDF ═══════════════
    def _export_pdf(self):
        if not SYSTEM_STATE.get("last_image"): self._toast(t("scan_first_pdf"), C_WARN); return
        p = filedialog.asksaveasfilename(defaultextension=".pdf")
        if not p: return
        pdf=FPDF(); pdf.add_page(); pdf.set_font("Arial",'B',16)
        pdf.cell(190, 10, f"{self.app_name} - Relatorio Analitico", ln=True, align='C')
        pdf.ln(10); pdf.set_font("Arial", size=12)
        pdf.cell(190, 10, f"Objeto: {SYSTEM_STATE['last_image']}", ln=True)
        if self.last_preds:
            for i,(name,score) in enumerate(self.last_preds[:3]):
                pdf.cell(190, 10, f"Top {i+1}: {name} - {int(score*100)}%", ln=True)
        pdf.cell(190, 10, f"Data: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}", ln=True)
        pdf.output(p); self._toast(f"{t('exported')} {os.path.basename(p)}")

if __name__ == "__main__":
    App().mainloop()
