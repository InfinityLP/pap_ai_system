import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import cv2, threading, time, os, datetime, re, json, logging, sys
from fpdf import FPDF
from core.system_state import SYSTEM_STATE, BASE_DIR
from vision.predict import load_model, predict_image
from reasoning.smart_response import generate_response
from interface.ui_constants import *
from interface.utils.pdf_generator import generate_advanced_pdf
from interface.views.app_tabs import AppTabsMixin


class App(ctk.CTk, AppTabsMixin):
    def __init__(self):
        super().__init__()
        self.app_name = "AetherFlora AI"
        self.author = "Gilberto Alejandro Otaño González"
        self.title(f"{self.app_name} - Pro Intelligence Dashboard")
        self.geometry("1100x900")
        self.minsize(1050, 800)
        self.configure(fg_color=C_BG)
        self.model = None
        self.classes = None
        self.cap = None
        self.is_camera_on = False
        self.current_tab = "dashboard"
        self.history_items = []
        self.last_preds = None
        self.loaded_image_path = None
        self.loaded_ctk_image = None
        self.chat_messages = []
        self.confidence_threshold = 50
        self.auto_save_reports = False
        self.camera_resolution = "640x480"
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.protocol("WM_DELETE_WINDOW", self._on_closing)
        
        self._show_splash()
        threading.Thread(target=self._init_backend, daemon=True).start()

    def _on_closing(self):
        logging.info("Graceful shutdown initiated.")
        if self.is_camera_on:
            self._stop_cam_silent()
        self.destroy()
        sys.exit(0)

    def _init_backend(self):
        """Initializes AI models and system backend components with pre-warming."""
        self.model, self.classes = load_model()
        
        # Pre-warming de modelos (dummy inference) para evitar lag en el primer uso
        try:
            import numpy as np
            from PIL import Image
            dummy_path = "dummy_warmup.jpg"
            Image.fromarray(np.zeros((224, 224, 3), dtype=np.uint8)).save(dummy_path)
            predict_image(self.model, self.classes, dummy_path)
            if os.path.exists(dummy_path):
                os.remove(dummy_path)
        except Exception:
            pass

        import threading
        from vision.ai_detector import get_detector
        threading.Thread(target=get_detector, daemon=True).start()
        self.after(0, self._setup_ui)

    def _show_splash(self):
        self.splash = ctk.CTkFrame(self, fg_color=C_BG)
        self.splash.place(relx=0, rely=0, relwidth=1, relheight=1)
        c = ctk.CTkFrame(self.splash, fg_color="transparent")
        c.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(c, text="🌿", font=ctk.CTkFont(size=60)).pack()
        ctk.CTkLabel(
            c,
            text="AETHERFLORA",
            font=ctk.CTkFont("Orbitron", 34, "bold"),
            text_color=C_ACCENT,
        ).pack(pady=10)
        pb = ctk.CTkProgressBar(c, width=320, height=4, progress_color=C_ACCENT)
        pb.pack(pady=20)
        pb.start()
        ctk.CTkLabel(
            c, text=t("boot"), font=ctk.CTkFont(size=11), text_color=C_TEXT_DIM
        ).pack()

    def _setup_ui(self):
        self.splash.destroy()
        self._sidebar_frame = ctk.CTkFrame(
            self, width=250, fg_color=C_SIDEBAR, corner_radius=0
        )
        self._sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self._sidebar_frame.grid_propagate(False)
        self._populate_sidebar()
        self.wrapper = ctk.CTkFrame(self, fg_color="transparent")
        self.wrapper.grid(row=0, column=1, sticky="nsew", padx=30, pady=(30, 55))
        self.wrapper.grid_columnconfigure(0, weight=1)
        self.wrapper.grid_rowconfigure(1, weight=1)
        self.hdr = self._build_header()
        self.hdr.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        self.tab_container = ctk.CTkFrame(self.wrapper, fg_color="transparent")
        self.tab_container.grid(row=1, column=0, sticky="nsew")
        self.tab_container.grid_columnconfigure(0, weight=1)
        self.tab_container.grid_rowconfigure(0, weight=1)
        self.switch_tab("dashboard")

    def _populate_sidebar(self):
        f = self._sidebar_frame
        for w in f.winfo_children():
            w.destroy()
        brand = ctk.CTkFrame(f, fg_color="transparent")
        brand.pack(pady=50, padx=20, fill="x")
        lb = ctk.CTkFrame(
            brand,
            width=45,
            height=45,
            corner_radius=12,
            fg_color=C_BG,
            border_width=2,
            border_color=C_ACCENT,
        )
        lb.pack(side="left")
        lb.pack_propagate(False)
        ctk.CTkLabel(lb, text="🌿", font=ctk.CTkFont(size=20)).place(
            relx=0.5, rely=0.5, anchor="center"
        )
        ctk.CTkLabel(
            brand,
            text="AetherFlora",
            font=ctk.CTkFont("Orbitron", 16, "bold"),
            text_color=C_ACCENT,
        ).pack(side="left", padx=12)
        self.nav_btns = {}
        nav = [
            ("dashboard", "dashboard", "🏠"),
            ("analysis_tab", "analysis", "🔬"),
            ("assistant_tab", "assistant", "🤖"),
            ("history_tab", "history", "📂"),
            ("config_tab", "config", "⚙️"),
        ]
        for tkey, key, icon in nav:
            btn = ctk.CTkButton(
                f,
                text=f"{icon}  {t(tkey)}",
                height=48,
                anchor="w",
                corner_radius=15,
                fg_color=C_ACCENT if key == self.current_tab else "transparent",
                text_color=C_BG if key == self.current_tab else C_TEXT,
                hover_color=C_CARD,
                font=ctk.CTkFont(size=14, weight="bold"),
                command=lambda k=key: self.switch_tab(k),
            )
            btn.pack(pady=5, padx=15, fill="x")
            self.nav_btns[key] = btn
        # Status bar
        status = ctk.CTkFrame(f, fg_color=C_CARD, corner_radius=15, height=50)
        status.pack(fill="x", padx=15, pady=(20, 0))
        status.pack_propagate(False)
        model_txt = "✅ EfficientNet" if self.model else "⏳ Loading..."
        
        ai_mode = SYSTEM_STATE.get("ai_mode", "gemini")
        ai_txt = "API" if ai_mode == "gemini" else "Local (Pollinations)"
        motor_lbl_text = f"IA: {ai_txt} | Visão: {model_txt}" if SYSTEM_STATE.get("language") == "PT" else f"IA: {ai_txt} | Visión: {model_txt}"
        
        ctk.CTkLabel(
            status,
            text=motor_lbl_text,
            font=ctk.CTkFont(size=9, weight="bold"),
            text_color=C_TEXT_DIM,
        ).place(relx=0.5, rely=0.5, anchor="center")
        # Author
        ctk.CTkButton(
            f,
            text=f"{t('dev_by')}\n{self.author[:17]}...",
            fg_color=C_CARD,
            corner_radius=20,
            height=80,
            text_color=C_ACCENT,
            font=ctk.CTkFont(size=11, weight="bold"),
            hover_color="#1A252E",
            command=self._show_author,
        ).pack(side="bottom", fill="x", padx=20, pady=40)

    def _build_header(self):
        f = ctk.CTkFrame(self.wrapper, fg_color="transparent")
        f.grid_columnconfigure(0, weight=1)
        self.hdr_title = ctk.CTkLabel(
            f,
            text="DASHBOARD",
            font=ctk.CTkFont("Orbitron", 24, "bold"),
            text_color=C_TEXT,
        )
        self.hdr_title.grid(row=0, column=0, sticky="w")
        self.hdr_date = ctk.CTkLabel(
            f,
            text=datetime.datetime.now().strftime("%d/%m/%Y"),
            font=ctk.CTkFont(size=12),
            text_color=C_TEXT_DIM,
        )
        self.hdr_date.grid(row=1, column=0, sticky="w")
        pill = ctk.CTkFrame(
            f,
            fg_color=C_SIDEBAR,
            corner_radius=20,
            width=110,
            height=45,
            border_width=1,
            border_color=C_BORDER,
        )
        pill.grid(row=0, column=1, rowspan=2, sticky="e")
        pill.grid_propagate(False)
        l = SYSTEM_STATE.get("language", "PT")
        self.btn_lang = ctk.CTkButton(
            pill,
            text=f"{'PT' if l=='PT' else 'ES'} ●",
            width=90,
            height=35,
            fg_color="transparent",
            text_color=C_ACCENT,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._toggle_lang,
        )
        self.btn_lang.place(relx=0.5, rely=0.5, anchor="center")
        return f

    def switch_tab(self, key):
        if self.current_tab == "dashboard" and key != "dashboard" and self.is_camera_on:
            self._stop_cam_silent()
        self.current_tab = key
        for k, btn in self.nav_btns.items():
            btn.configure(
                fg_color=C_ACCENT if k == key else "transparent",
                text_color=C_BG if k == key else C_TEXT,
            )
        for w in self.tab_container.winfo_children():
            w.destroy()
        {
            "dashboard": self._tab_dash,
            "analysis": self._tab_analysis,
            "assistant": self._tab_assist,
            "history": self._tab_hist,
            "config": self._tab_config,
        }.get(key, self._tab_dash)()

    # ═══════════════ TOAST ═══════════════
    def _toast(self, msg, color=C_ACCENT):
        toast = ctk.CTkFrame(self, fg_color=color, corner_radius=12, height=40)
        toast.place(relx=0.5, rely=0.05, anchor="center")
        ctk.CTkLabel(
            toast,
            text=f"  {msg}  ",
            text_color=C_BG if color == C_ACCENT else "white",
            font=ctk.CTkFont(size=12, weight="bold"),
        ).pack(padx=15, pady=8)
        self.after(2500, toast.destroy)

    # ═══════════════ DASHBOARD ═══════════════
    def _camera_worker(self):
        """Background thread for continuous webcam frame reading, ensuring safe release."""
        try:
            while self.is_camera_on and self.cap and self.cap.isOpened():
                ret, frame = self.cap.read()
                if ret:
                    self._last_frame = frame
                    img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                    # Preserve aspect ratio
                    resample_filter = Image.Resampling.LANCZOS if hasattr(Image, 'Resampling') else Image.LANCZOS
                    img.thumbnail((640, 480), getattr(Image, 'Resampling', Image).LANCZOS)
                    ctkimg = ctk.CTkImage(img, size=img.size)
                    if hasattr(self, "img_lbl") and self.img_lbl.winfo_exists():
                        self.after(0, lambda img_c=ctkimg: self.img_lbl.configure(image=img_c))
                else:
                    self.after(0, self._handle_cam_disconnect)
                    break
                time.sleep(0.016)
        except Exception as e:
            logging.error(f"Camera worker error: {e}")
            if self.winfo_exists():
                self.after(0, self._handle_cam_disconnect)
        finally:
            if not self.is_camera_on and self.cap and self.cap.isOpened():
                self.cap.release()

    def _handle_cam_disconnect(self):
        if self.is_camera_on:
            self._toast("⚠️ Camera disconnect / Error", C_DANGER)
            self._stop_camera()

    def _toggle_camera(self):
        """Toggles the webcam state and requests GDPR consent if first time."""
        config_path = os.path.join(BASE_DIR, "data", "config.json")
        gdpr_accepted = False
        try:
            if os.path.exists(config_path):
                with open(config_path, "r") as f:
                    gdpr_accepted = json.load(f).get("gdpr_accepted", False)
        except Exception as e:
            logging.warning(f"Failed to read config: {e}")
            
        if not gdpr_accepted:
            lang = SYSTEM_STATE.get("language", "PT")
            msg = "El sistema procesará tu imagen en vivo. Ningún dato personal es enviado a servidores de terceros.\n\n¿Aceptas activar la cámara?" if lang == "ES" else "O sistema processará a sua imagem ao vivo. Nenhum dado pessoal é enviado para servidores de terceiros.\n\nAceita ativar a câmara?"
            if not messagebox.askyesno("Privacidad (GDPR)", msg):
                return
            try:
                conf = {}
                if os.path.exists(config_path):
                    with open(config_path, "r") as f:
                        conf = json.load(f)
                conf["gdpr_accepted"] = True
                os.makedirs(os.path.dirname(config_path), exist_ok=True)
                with open(config_path, "w") as f:
                    json.dump(conf, f)
            except Exception as e:
                logging.error(f"Failed to save GDPR config: {e}")

        if not self.is_camera_on:
            def _open_cam():
                cap = cv2.VideoCapture(0)
                def _on_opened():
                    if not cap.isOpened():
                        self._toast(t("cam_no"), C_DANGER)
                        return
                    self.cap = cap
                    self.is_camera_on = True
                    if hasattr(self, "monitor_overlay"):
                        self.monitor_overlay.place_forget()
                    self.cam_controls.grid(row=3, column=0, sticky="ew", padx=25, pady=(5, 15))
                    self.cam_badge.configure(fg_color=C_ACCENT)
                    self.curr_cam_lbl.configure(text="LIVE", text_color=C_BG)
                    threading.Thread(target=self._camera_worker, daemon=True).start()
                self.after(0, _on_opened)
            threading.Thread(target=_open_cam, daemon=True).start()
        else:
            self._stop_camera()

    def _stop_camera(self):
        self.is_camera_on = False
        if self.cap:
            self.cap.release()
            self.cap = None
        if hasattr(self, "cam_badge") and self.cam_badge.winfo_exists():
            self.cam_badge.configure(fg_color=C_CAM_OFF)
        if hasattr(self, "curr_cam_lbl") and self.curr_cam_lbl.winfo_exists():
            self.curr_cam_lbl.configure(text="CAM OFF", text_color="white")
        try:
            if hasattr(self, "cam_controls") and self.cam_controls.winfo_exists():
                self.cam_controls.grid_forget()
        except Exception:
            pass
        if hasattr(self, "monitor_overlay") and self.monitor_overlay.winfo_exists():
            self.monitor_overlay.place(relx=0.5, rely=0.5, anchor="center")
        if hasattr(self, "img_lbl") and self.img_lbl.winfo_exists():
            self.img_lbl.configure(image="")

    def _stop_cam_silent(self):
        self.is_camera_on = False
        if self.cap:
            self.cap.release()
            self.cap = None

    def _snap_scan(self):
        if not self.cap or not hasattr(self, "_last_frame"):
            return
        frame = self._last_frame
        os.makedirs(os.path.join(BASE_DIR, "data"), exist_ok=True)
        p = os.path.join(BASE_DIR, "data", "last_snap.png")
        cv2.imwrite(p, frame)
        self._stop_camera()
        self._run_scan(p)

    def _run_scan(self, p):
        if hasattr(self, "monitor_overlay") and self.monitor_overlay.winfo_exists():
            self.monitor_overlay.place_forget()
        img = Image.open(p)
        img.thumbnail((640, 480), getattr(Image, 'Resampling', Image).LANCZOS)
        ctkimg = ctk.CTkImage(img, size=img.size)
        self.loaded_image_path = p
        SYSTEM_STATE["last_image_path"] = p
        self.loaded_ctk_image = ctkimg
        self.img_lbl.configure(image=ctkimg)
        laser = ctk.CTkFrame(self.monitor, height=3, fg_color=C_ACCENT)
        laser.place(relx=0.1, rely=0.2, relwidth=0.8)

        def anim(y):
            if y < 0.85:
                laser.place(rely=y)
                self.after(20, lambda: anim(y + 0.05))
            else:
                laser.place_forget()
                bf = ctk.CTkFrame(self.monitor, fg_color="transparent")
                bf.place(relx=0.5, rely=0.92, anchor="center")
                ctk.CTkButton(
                    bf,
                    text=t("new_scan"),
                    width=110,
                    height=30,
                    corner_radius=10,
                    fg_color=C_SIDEBAR,
                    border_width=1,
                    border_color=C_ACCENT,
                    text_color=C_ACCENT,
                    font=ctk.CTkFont(size=11, weight="bold"),
                    command=self._reset_vision,
                ).pack(side="left", padx=4)

        anim(0.2)
        threading.Thread(target=self._vision_work, args=(p,), daemon=True).start()

    def _vision_work(self, p):
        preds = predict_image(self.model, self.classes, p)
        self.last_preds = preds
        SYSTEM_STATE["last_image"] = preds[0][0]
        self.after(0, self._fill_top3, preds)
        import os
        gallery_dir = "data/gallery"
        os.makedirs(gallery_dir, exist_ok=True)
        img_id = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        gallery_path = f"{gallery_dir}/scan_{img_id}.jpg"
        
        try:
            from PIL import Image
            img = Image.open(p)
            img.thumbnail((150, 150), getattr(Image, 'Resampling', Image).LANCZOS)
            img.save(gallery_path, "JPEG")
        except Exception as e:
            logging.warning(f"Error thumbnailing scan: {e}")
            gallery_path = p
            
        def _cleanup_gallery():
            try:
                files = [os.path.join(gallery_dir, f) for f in os.listdir(gallery_dir) if f.startswith("scan_")]
                files.sort(key=os.path.getctime)
                while len(files) > 100:
                    os.remove(files.pop(0))
            except Exception as e:
                logging.warning(f"Error cleaning gallery: {e}")
        threading.Thread(target=_cleanup_gallery, daemon=True).start()
        
        if len(self.history_items) >= 500:
            self.history_items = self.history_items[:499]
            
        self.history_items.insert(
            0,
            (
                preds[0][0],
                f"{int(preds[0][1]*100)}%",
                datetime.datetime.now().strftime("%H:%M"),
                gallery_path
            ),
        )
        
        # Format the vision message (it can now be multiple fruits if YOLO detected them)
        msg = f"🔬 Detección:\n"
        for idx, (name, score) in enumerate(preds):
            if idx > 0: msg += ", "
            msg += f"**{name}** ({int(score*100)}%)"
        
        # Run AI detection in background
        from vision.ai_detector import detect_ai_image
        ai_score = detect_ai_image(p)
        if ai_score >= 0:
            ai_pct = int(ai_score * 100)
            lang = SYSTEM_STATE.get("language", "PT")
            if lang == "PT":
                msg += f"\n\n🤖 Esta imagem tem {ai_pct}% de probabilidade de ser gerada por IA."
            else:
                msg += f"\n\n🤖 Esta imagen tiene un {ai_pct}% de probabilidad de ser generada por IA."
            
        self.chat_messages.append(("bot", msg))

    def _reset_vision(self):
        self.loaded_image_path = None
        self.loaded_ctk_image = None
        self.last_preds = None
        self.switch_tab("dashboard")

    # ═══════════════ LANGUAGE ═══════════════
    def _toggle_lang(self):
        SYSTEM_STATE["language"] = "ES" if SYSTEM_STATE["language"] == "PT" else "PT"
        l = SYSTEM_STATE["language"]
        self.btn_lang.configure(text=f"{l} ●")
        self._populate_sidebar()  # Rebuild sidebar with new language
        self.switch_tab(self.current_tab)

    # ═══════════════ AUTHOR ═══════════════
    def _show_author(self):
        pop = ctk.CTkToplevel(self)
        pop.title("Info")
        pop.geometry("450x530")
        pop.configure(fg_color=C_BG)
        pop.attributes("-topmost", True)
        inner = ctk.CTkFrame(
            pop,
            fg_color=C_CARD,
            corner_radius=25,
            border_width=1,
            border_color=C_ACCENT,
        )
        inner.pack(padx=20, pady=20, fill="both", expand=True)
        ctk.CTkLabel(inner, text="🌿", font=ctk.CTkFont(size=50)).pack(pady=(30, 10))
        ctk.CTkLabel(
            inner,
            text=self.app_name,
            font=ctk.CTkFont("Orbitron", 22, "bold"),
            text_color=C_ACCENT,
        ).pack()
        ctk.CTkLabel(
            inner,
            text=f"EQUIPA DE DESENVOLVIMENTO\n\nEngenheiro de IA:\n{self.author}\n\nAetherFlora utiliza redes neurais\npara identificar frutas (Top 3)\ne possui assistente IA completo.\n\nSISTEMA: V4.0 Stable\nLOCAL: Portugal, 2026",
            font=ctk.CTkFont(size=12),
            text_color=C_TEXT,
            justify="center",
        ).pack(pady=20)
        ctk.CTkButton(
            inner,
            text="FECHAR",
            width=150,
            fg_color=C_ACCENT,
            text_color=C_BG,
            font=ctk.CTkFont(weight="bold"),
            command=pop.destroy,
        ).pack(side="bottom", pady=30)

    # ═══════════════ PDF ═══════════════
    def _export_pdf(self):
        if not self.history_items and not SYSTEM_STATE.get("last_image"):
            self._toast(t("scan_first_pdf"), C_WARN)
            return

        dialog = ctk.CTkToplevel(self)
        dialog.title(t("export_pdf"))
        dialog.geometry("400x250")
        dialog.configure(fg_color=C_BG)
        dialog.attributes("-topmost", True)

        ctk.CTkLabel(
            dialog,
            text="O que deseja exportar?" if SYSTEM_STATE.get("language") == "PT" else "¿Qué deseas exportar?",
            font=ctk.CTkFont("Orbitron", 16, "bold"),
            text_color=C_ACCENT,
        ).pack(pady=(30, 20))

        def _do_export(mode):
            dialog.destroy()
            p = filedialog.asksaveasfilename(defaultextension=".pdf")
            if not p:
                return
            
            # Llamar al generador de PDF avanzado que está en un thread separado para no bloquear la UI por el LLM
            def _async_export():
                try:
                    generate_advanced_pdf(
                        self.app_name, 
                        self.history_items, 
                        self.last_preds, 
                        mode, 
                        p
                    )
                    self._toast(f"{t('exported')} {os.path.basename(p)}")
                except Exception as e:
                    self._toast(f"Error PDF: {e}", C_DANGER)
            
            threading.Thread(target=_async_export, daemon=True).start()

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkButton(
            btn_frame,
            text="Último Análise" if SYSTEM_STATE.get("language") == "PT" else "Último Análisis",
            height=40,
            fg_color=C_VIOLET,
            font=ctk.CTkFont(weight="bold"),
            command=lambda: _do_export("last")
        ).pack(side="left", expand=True, padx=10)
        
        ctk.CTkButton(
            btn_frame,
            text="Histórico Completo" if SYSTEM_STATE.get("language") == "PT" else "Historial Completo",
            height=40,
            fg_color=C_ACCENT,
            text_color=C_BG,
            font=ctk.CTkFont(weight="bold"),
            command=lambda: _do_export("all")
        ).pack(side="right", expand=True, padx=10)


if __name__ == "__main__":
    App().mainloop()
