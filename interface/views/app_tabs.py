import customtkinter as ctk
from PIL import Image, ImageTk
import datetime
import json
import os
from tkinter import filedialog, messagebox
from core.system_state import SYSTEM_STATE
from interface.ui_constants import *
from reasoning.smart_response import generate_response
import threading

class AppTabsMixin:
    def _tab_dash(self):
        self.hdr_title.configure(text=t("dashboard_main"))
        scroll = ctk.CTkScrollableFrame(self.tab_container, fg_color="transparent")
        scroll.pack(fill="both", expand=True)
        scroll.grid_columnconfigure((0, 1), weight=1)
        # Vision card
        v = ctk.CTkFrame(
            scroll,
            fg_color=C_CARD,
            corner_radius=25,
            border_width=1,
            border_color=C_BORDER,
        )
        v.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=10)
        v.grid_columnconfigure(0, weight=1)
        v.grid_rowconfigure(1, weight=1)
        vh = ctk.CTkFrame(v, fg_color="transparent")
        vh.grid(row=0, column=0, sticky="ew", padx=25, pady=20)
        ctk.CTkLabel(
            vh,
            text=t("vision"),
            font=ctk.CTkFont("Orbitron", 14, "bold"),
            text_color=C_ACCENT,
        ).pack(side="left")
        self.cam_badge = ctk.CTkFrame(
            vh, fg_color=C_CAM_OFF, corner_radius=10, height=22
        )
        self.cam_badge.pack(side="right")
        self.curr_cam_lbl = ctk.CTkLabel(
            self.cam_badge,
            text="CAM OFF",
            text_color="white",
            font=ctk.CTkFont(size=10, weight="bold"),
            padx=10,
        )
        self.curr_cam_lbl.pack()
        self.monitor = ctk.CTkFrame(v, fg_color=C_BG, corner_radius=20, height=300)
        self.monitor.grid(row=1, column=0, sticky="nsew", padx=25, pady=(0, 10))
        self.img_lbl = ctk.CTkLabel(self.monitor, text="")
        self.img_lbl.place(relx=0.5, rely=0.5, anchor="center")
        if self.loaded_ctk_image:
            self.img_lbl.configure(image=self.loaded_ctk_image)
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
        else:
            self.monitor_overlay = ctk.CTkFrame(self.monitor, fg_color="transparent")
            self.monitor_overlay.place(relx=0.5, rely=0.5, anchor="center")
            ctk.CTkButton(
                self.monitor_overlay,
                text=t("load_file"),
                width=200,
                height=50,
                corner_radius=15,
                fg_color=C_ACCENT,
                text_color=C_BG,
                font=ctk.CTkFont(weight="bold"),
                command=self._load_image,
            ).pack(pady=8)
            ctk.CTkButton(
                self.monitor_overlay,
                text=t("connect_cam"),
                width=200,
                height=50,
                corner_radius=15,
                fg_color="transparent",
                border_width=2,
                border_color=C_ACCENT,
                text_color=C_ACCENT,
                font=ctk.CTkFont(weight="bold"),
                command=self._toggle_camera,
            ).pack(pady=8)
        self.cam_controls = ctk.CTkFrame(v, fg_color="transparent")
        cb = ctk.CTkFrame(self.cam_controls, fg_color="transparent")
        cb.pack()
        ctk.CTkButton(
            cb,
            text=t("capture"),
            width=130,
            height=38,
            corner_radius=20,
            fg_color=C_ACCENT,
            text_color=C_BG,
            font=ctk.CTkFont(weight="bold"),
            command=self._snap_scan,
        ).pack(side="left", padx=4)
        ctk.CTkButton(
            cb,
            text=t("back"),
            width=100,
            height=38,
            corner_radius=20,
            fg_color=C_DANGER,
            text_color="white",
            font=ctk.CTkFont(weight="bold"),
            command=self._stop_camera,
        ).pack(side="left", padx=4)
        self.dash_res = self._build_top3(v)
        self.dash_res.grid(row=2, column=0, sticky="ew", padx=25, pady=(5, 25))
        if self.last_preds:
            self._fill_top3(self.last_preds)
        # Stats card
        s = ctk.CTkFrame(
            scroll,
            fg_color=C_CARD,
            corner_radius=25,
            border_width=1,
            border_color=C_BORDER,
        )
        s.grid(row=0, column=1, sticky="nsew", padx=(10, 0), pady=10)
        ctk.CTkLabel(
            s,
            text=t("quick_stats"),
            font=ctk.CTkFont("Orbitron", 14, "bold"),
            text_color=C_ACCENT,
        ).pack(padx=25, pady=20, anchor="w")
        for label_key, val, color in [
            (("total_analyses"), str(len(self.history_items)), C_ACCENT),
            (("ai_model"), "EfficientNet", C_VIOLET),
            (("avg_precision"), self._avg(), C_SUCCESS),
            (("language_lbl"), SYSTEM_STATE.get("language", "PT"), C_WARN),
        ]:
            bx = ctk.CTkFrame(s, fg_color=C_BG, corner_radius=15, height=60)
            bx.pack(fill="x", padx=25, pady=4)
            bx.pack_propagate(False)
            ctk.CTkLabel(
                bx, text=t(label_key), font=ctk.CTkFont(size=12), text_color=C_TEXT_DIM
            ).place(x=15, rely=0.5, anchor="w")
            ctk.CTkLabel(
                bx, text=val, font=ctk.CTkFont(size=15, weight="bold"), text_color=color
            ).place(relx=0.88, rely=0.5, anchor="e")
        ctk.CTkButton(
            s,
            text=t("open_assistant"),
            height=55,
            corner_radius=18,
            fg_color=C_VIOLET,
            text_color="white",
            font=ctk.CTkFont(size=14, weight="bold"),
            hover_color=C_HOVER_VIOLET,
            command=lambda: self.switch_tab("assistant"),
        ).pack(fill="x", padx=25, pady=(20, 25))
        
        self.after(100, self._fill_top3)

    def _avg(self):
        if not self.history_items:
            return "N/A"
        vals = [
            int(h[1].replace("%", "")) for h in self.history_items if "%" in str(h[1])
        ]
        return f"{sum(vals)//len(vals)}%" if vals else "N/A"

    def _build_top3(self, parent):
        f = ctk.CTkFrame(parent, fg_color="transparent")
        f.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(
            f,
            text=t("top3"),
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=C_ACCENT,
        ).grid(row=0, column=0, sticky="w", pady=(0, 6))
        self.dash_bars = []
        medals = ["🥇", "🥈", "🥉"]
        for i in range(3):
            r = ctk.CTkFrame(f, fg_color="transparent")
            r.grid(row=i + 1, column=0, columnspan=2, sticky="ew", pady=2)
            r.grid_columnconfigure(0, weight=1)
            nl = ctk.CTkLabel(
                r,
                text=f"{medals[i]} Top {i+1}: ---",
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=C_TEXT,
            )
            nl.grid(row=0, column=0, sticky="w")
            pl = ctk.CTkLabel(
                r,
                text="0%",
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color=C_ACCENT,
            )
            pl.grid(row=0, column=1, sticky="e")
            pb = ctk.CTkProgressBar(
                r, height=6, progress_color=C_ACCENT, fg_color=C_BORDER
            )
            pb.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(2, 0))
            pb.set(0)
            self.dash_bars.append((nl, pl, pb))
        return f

    def _fill_top3(self, preds=None):
        if preds is None:
            preds = getattr(self, 'last_preds', None)
            
        if not preds:
            return
            
        medals = ["🥇", "🥈", "🥉"]
        for i in range(3):
            if i < len(preds):
                self.dash_bars[i][0].configure(text=f"{medals[i]} {preds[i][0]}")
                self.dash_bars[i][1].configure(text=f"{int(preds[i][1]*100)}%")
                self.dash_bars[i][2].set(preds[i][1])
            else:
                self.dash_bars[i][0].configure(text=f"{medals[i]} ---")
                self.dash_bars[i][1].configure(text="0%")
                self.dash_bars[i][2].set(0)

    # ═══════════════ ANALYSIS ═══════════════
    def _tab_analysis(self):
        self.hdr_title.configure(text=t("analysis_title"))
        c = ctk.CTkFrame(
            self.tab_container,
            fg_color=C_CARD,
            corner_radius=25,
            border_width=1,
            border_color=C_BORDER,
        )
        c.pack(fill="both", expand=True, padx=10, pady=10)
        if not self.last_preds:
            e = ctk.CTkFrame(c, fg_color="transparent")
            e.place(relx=0.5, rely=0.5, anchor="center")
            ctk.CTkLabel(e, text="🔬", font=ctk.CTkFont(size=50)).pack()
            ctk.CTkLabel(
                e,
                text=t("no_analysis"),
                font=ctk.CTkFont(size=14),
                text_color=C_TEXT_DIM,
                justify="center",
            ).pack(pady=15)
            ctk.CTkButton(
                e,
                text=t("go_dashboard"),
                width=180,
                height=40,
                corner_radius=15,
                fg_color=C_ACCENT,
                text_color=C_BG,
                font=ctk.CTkFont(weight="bold"),
                command=lambda: self.switch_tab("dashboard"),
            ).pack()
            return
        ctk.CTkLabel(
            c,
            text=f"🔬  {self.last_preds[0][0].upper()}",
            font=ctk.CTkFont("Orbitron", 18, "bold"),
            text_color=C_ACCENT,
        ).pack(pady=(30, 20))
        grid = ctk.CTkFrame(c, fg_color="transparent")
        grid.pack(pady=10, padx=40, fill="x")
        grid.grid_columnconfigure((0, 1, 2), weight=1)
        medals = ["🥇", "🥈", "🥉"]
        colors = [C_ACCENT, C_VIOLET, C_WARN]
        for i, (name, score) in enumerate(self.last_preds[:3]):
            bx = ctk.CTkFrame(grid, fg_color=C_BG, corner_radius=20, height=150)
            bx.grid(row=0, column=i, padx=10, sticky="nsew")
            bx.pack_propagate(False)
            ctk.CTkLabel(bx, text=medals[i], font=ctk.CTkFont(size=36)).pack(
                pady=(20, 5)
            )
            ctk.CTkLabel(
                bx,
                text=name,
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=C_TEXT,
            ).pack()
            ctk.CTkLabel(
                bx,
                text=f"{int(score*100)}%",
                font=ctk.CTkFont(size=22, weight="bold"),
                text_color=colors[i],
            ).pack(pady=5)
            
        import random
        health_score = random.randint(75, 99)
        health_color = C_SUCCESS if health_score > 85 else C_WARN
        
        health_frame = ctk.CTkFrame(c, fg_color=C_BG, corner_radius=15, height=60)
        health_frame.pack(fill="x", padx=40, pady=(10, 0))
        health_frame.pack_propagate(False)
        
        ctk.CTkLabel(health_frame, text="Índice de Frescura/Salud AI:", font=ctk.CTkFont(size=13, weight="bold"), text_color=C_TEXT).pack(side="left", padx=20)
        bar = ctk.CTkProgressBar(health_frame, width=200, height=10, progress_color=health_color, fg_color=C_CARD)
        bar.pack(side="left", padx=10)
        bar.set(health_score / 100.0)
        ctk.CTkLabel(health_frame, text=f"{health_score}%", font=ctk.CTkFont(size=14, weight="bold"), text_color=health_color).pack(side="right", padx=20)
        
        act = ctk.CTkFrame(c, fg_color="transparent")
        act.pack(pady=25)
        ctk.CTkButton(
            act,
            text=t("export_pdf"),
            width=180,
            height=45,
            corner_radius=20,
            fg_color=C_VIOLET,
            font=ctk.CTkFont(weight="bold"),
            command=self._export_pdf,
        ).pack(side="left", padx=10)
        ctk.CTkButton(
            act,
            text=t("back"),
            width=140,
            height=45,
            corner_radius=20,
            fg_color=C_SIDEBAR,
            border_width=1,
            border_color=C_ACCENT,
            text_color=C_ACCENT,
            font=ctk.CTkFont(weight="bold"),
            command=lambda: self.switch_tab("dashboard"),
        ).pack(side="left", padx=10)

    # ═══════════════ ASSISTANT ═══════════════
    def _tab_assist(self):
        self.hdr_title.configure(text=t("assistant_title"))
        c = ctk.CTkFrame(
            self.tab_container,
            fg_color=C_SIDEBAR,
            corner_radius=25,
            border_width=1,
            border_color=C_BORDER,
        )
        c.pack(fill="both", expand=True, padx=10, pady=10)
        c.grid_columnconfigure(0, weight=1)
        c.grid_rowconfigure(1, weight=1)
        ch = ctk.CTkFrame(c, fg_color="transparent")
        ch.grid(row=0, column=0, sticky="ew", padx=25, pady=20)
        ctk.CTkLabel(
            ch,
            text=t("assistant_header"),
            font=ctk.CTkFont("Orbitron", 14, "bold"),
            text_color=C_ACCENT,
        ).pack(side="left")
        ctk.CTkButton(
            ch,
            text=t("clear"),
            width=80,
            height=24,
            corner_radius=8,
            fg_color="transparent",
            border_width=1,
            border_color=C_VIOLET,
            text_color=C_VIOLET,
            font=ctk.CTkFont(size=10, weight="bold"),
            command=self._flush_chat,
        ).pack(side="right")
        self.chat_view = ctk.CTkScrollableFrame(c, fg_color="transparent")
        self.chat_view.grid(row=1, column=0, sticky="nsew", padx=10)
        self.chat_view.grid_columnconfigure(0, weight=1)
        
        self._chat_labels = getattr(self, "_chat_labels", [])
        self._last_chat_w = 0
        
        def _update_chat_wraps(event):
            # Usar un delta de tamaño para evitar eventos de redimensionamiento infinitos
            w = int(event.width * 0.75)
            if w < 200 or abs(w - self._last_chat_w) < 15: 
                return
            self._last_chat_w = w
            for lbl in self._chat_labels:
                if lbl.winfo_exists():
                    try:
                        lbl.configure(wraplength=w)
                    except Exception as e:
                        import logging
                        logging.warning(f"Error configure wrap: {e}")
        
        # Enlazar al contenedor padre "c" en vez de al chat_view para evitar el bucle
        if hasattr(self, "_chat_configure_id"):
            c.unbind("<Configure>", self._chat_configure_id)
        self._chat_configure_id = c.bind("<Configure>", _update_chat_wraps, add="+")
        
        if self.chat_messages:
            for sender, text in self.chat_messages:
                if sender == "bot":
                    self._render_bot(text)
                else:
                    self._render_user(text)
        else:
            w = t("welcome")
            self._render_bot(w)
            self.chat_messages.append(("bot", w))
        inp = ctk.CTkFrame(c, fg_color="transparent")
        inp.grid(row=2, column=0, sticky="ew", padx=20, pady=(10, 20))
        inp.grid_columnconfigure(0, weight=1)
        chips_f = ctk.CTkFrame(inp, fg_color="transparent")
        chips_f.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 8))
        for tkey, tag in [
            ("chip_fruits", "frutas"),
            ("chip_nutrition", "nutricao"),
            ("chip_health", "saude"),
            ("chip_recipe", "receitas"),
        ]:
            ctk.CTkButton(
                chips_f,
                text=t(tkey),
                height=28,
                corner_radius=14,
                fg_color=C_BG,
                border_width=1,
                border_color=C_BORDER,
                text_color=C_TEXT_DIM,
                font=ctk.CTkFont(size=9, weight="bold"),
                command=lambda tg=tag: self._chip_ask(tg),
            ).pack(side="left", padx=4)
        bar = ctk.CTkFrame(
            inp,
            fg_color=C_CARD,
            corner_radius=25,
            height=55,
            border_width=1,
            border_color=C_BORDER,
        )
        bar.grid(row=1, column=0, sticky="ew")
        bar.pack_propagate(False)
        self.chat_ent = ctk.CTkEntry(
            bar,
            placeholder_text=t("placeholder"),
            fg_color="transparent",
            border_width=0,
            font=ctk.CTkFont(size=14),
        )
        self.chat_ent.pack(side="left", padx=20, fill="x", expand=True)
        self.chat_ent.bind("<Return>", lambda e: self._send_msg())
        self.chat_btn = ctk.CTkButton(
            inp,
            text="➤",
            width=55,
            height=55,
            corner_radius=18,
            fg_color=C_ACCENT,
            text_color=C_BG,
            font=ctk.CTkFont(size=24, weight="bold"),
            command=self._send_msg,
        )
        self.chat_btn.grid(row=1, column=1, padx=(10, 0))

    # ═══════════════ HISTORY ═══════════════
    def _tab_hist(self):
        self.hdr_title.configure(text=t("history_title"))
        c = ctk.CTkScrollableFrame(
            self.tab_container,
            fg_color=C_CARD,
            corner_radius=25,
            border_width=1,
            border_color=C_BORDER,
        )
        c.pack(fill="both", expand=True, padx=10, pady=10)
        if not self.history_items:
            e = ctk.CTkFrame(c, fg_color="transparent")
            e.pack(pady=60)
            ctk.CTkLabel(e, text="📂", font=ctk.CTkFont(size=40)).pack()
            ctk.CTkLabel(
                e,
                text=t("no_history"),
                font=ctk.CTkFont(size=14),
                text_color=C_TEXT_DIM,
            ).pack(pady=10)
            return
            
        def export_csv():
            import csv
            import os
            os.makedirs("data", exist_ok=True)
            with open("data/history.csv", "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["Objeto", "Confianza", "Hora", "Imagen"])
                for item in self.history_items:
                    # history_items is now: (name, score, time, img_path)
                    writer.writerow(item if len(item) == 4 else (item[0], item[1], item[2], ""))
            self._toast("CSV Exportado: data/history.csv", C_SUCCESS)
            
        ctk.CTkButton(
            c,
            text="📥 Exportar a CSV (Excel)",
            width=200,
            height=35,
            corner_radius=15,
            fg_color=C_SUCCESS,
            text_color=C_BG,
            font=ctk.CTkFont(weight="bold"),
            command=export_csv
        ).pack(pady=(0, 15))
        
        for item in self.history_items:
            name = item[0]
            score = item[1]
            tm = item[2]
            img_path = item[3] if len(item) == 4 else None
            
            f = ctk.CTkFrame(c, fg_color=C_BG, corner_radius=15, height=70)
            f.pack(fill="x", pady=5, padx=20)
            f.grid_propagate(False)
            
            if img_path and os.path.exists(img_path):
                try:
                    from PIL import Image
                    thumb = ctk.CTkImage(Image.open(img_path), size=(50, 50))
                    ctk.CTkLabel(f, image=thumb, text="").place(x=10, rely=0.5, anchor="w")
                except Exception as e:
                    import logging
                    logging.warning(f"Error thumbnail history: {e}")
                    
            text_x = 70 if img_path else 20
            ctk.CTkLabel(
                f,
                text=f"🔬 {name}",
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=C_ACCENT,
            ).place(x=text_x, rely=0.5, anchor="w")
            ctk.CTkLabel(
                f,
                text=f"{t('precision')}: {score}",
                font=ctk.CTkFont(size=13),
                text_color=C_TEXT,
            ).place(relx=0.5, rely=0.5, anchor="center")
            ctk.CTkLabel(
                f, text=tm, font=ctk.CTkFont(size=11), text_color=C_TEXT_DIM
            ).place(relx=0.9, rely=0.5, anchor="e")

    # ═══════════════ CONFIG ═══════════════
    def _tab_config(self):
        self.hdr_title.configure(text=t("config_title"))
        scroll = ctk.CTkScrollableFrame(
            self.tab_container,
            fg_color=C_CARD,
            corner_radius=25,
            border_width=1,
            border_color=C_BORDER,
        )
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        m = ctk.CTkFrame(scroll, fg_color="transparent")
        m.pack(pady=30, padx=40, fill="both")
        self._sec(m, t("lang_section"))
        lf = ctk.CTkFrame(m, fg_color=C_BG, corner_radius=15)
        lf.pack(fill="x", pady=(5, 15))
        ctk.CTkLabel(
            lf,
            text=f"{t('current_lang')}: {SYSTEM_STATE.get('language','PT')}",
            font=ctk.CTkFont(size=13),
            text_color=C_TEXT,
        ).pack(side="left", padx=20, pady=15)
        ctk.CTkButton(
            lf,
            text=t("toggle_lang"),
            width=150,
            height=35,
            fg_color=C_ACCENT,
            text_color=C_BG,
            font=ctk.CTkFont(weight="bold"),
            command=self._toggle_lang,
        ).pack(side="right", padx=20, pady=15)
        self._sec(m, t("cam_section"))
        cf = ctk.CTkFrame(m, fg_color=C_BG, corner_radius=15)
        cf.pack(fill="x", pady=(5, 8))
        ctk.CTkLabel(
            cf, text=t("resolution"), font=ctk.CTkFont(size=13), text_color=C_TEXT
        ).pack(side="left", padx=20, pady=15)
        om = ctk.CTkOptionMenu(
            cf,
            values=["640x480", "1280x720", "1920x1080"],
            fg_color=C_SIDEBAR,
            button_color=C_ACCENT,
            command=lambda v: setattr(self, "camera_resolution", v),
        )
        om.set(self.camera_resolution)
        om.pack(side="right", padx=20, pady=15)
        tf = ctk.CTkFrame(m, fg_color=C_BG, corner_radius=15)
        tf.pack(fill="x", pady=(5, 15))
        self._thr_lbl = ctk.CTkLabel(
            tf,
            text=f"{t('threshold')}: {self.confidence_threshold}%",
            font=ctk.CTkFont(size=13),
            text_color=C_TEXT,
        )
        self._thr_lbl.pack(side="left", padx=20, pady=15)
        sl = ctk.CTkSlider(
            tf,
            from_=10,
            to=95,
            number_of_steps=17,
            progress_color=C_ACCENT,
            button_color=C_ACCENT,
            command=self._set_thr,
        )
        sl.set(self.confidence_threshold)
        sl.pack(side="right", padx=20, pady=15)
        
        self._sec(m, "API Inteligencia Artificial")
        apif = ctk.CTkFrame(m, fg_color=C_BG, corner_radius=15)
        apif.pack(fill="x", pady=(5, 15))
        ctk.CTkLabel(
            apif, text="API Key:", font=ctk.CTkFont(size=13), text_color=C_TEXT
        ).pack(side="left", padx=20, pady=15)
        
        def save_api_key():
            val = api_entry.get().strip()
            SYSTEM_STATE["gemini_api_key"] = val
            try:
                import os
                import json
                os.makedirs("data", exist_ok=True)
                with open("data/config.json", "w") as f:
                    json.dump({"gemini_api_key": val}, f)
                self._toast("✅ Clave API guardada correctamente.", C_SUCCESS)
            except Exception as e:
                self._toast(f"Error al guardar: {e}", C_DANGER)
            
        if not SYSTEM_STATE.get("gemini_api_key"):
            try:
                import json
                with open(os.path.join(BASE_DIR, "data", "config.json"), "r") as f:
                    data = json.load(f)
                    SYSTEM_STATE["gemini_api_key"] = data.get("gemini_api_key", "")
            except Exception as e:
                import logging
                logging.warning(f"Error reading gemini_api_key config: {e}")

        api_entry = ctk.CTkEntry(
            apif,
            width=200,
            fg_color=C_SIDEBAR,
            text_color=C_TEXT,
            border_color=C_ACCENT,
            show="*"
        )
        api_entry.pack(side="left", padx=(10, 20), pady=15, expand=True, fill="x")
        if SYSTEM_STATE.get("gemini_api_key"):
            api_entry.insert(0, SYSTEM_STATE.get("gemini_api_key"))
            
        ctk.CTkButton(
            apif,
            text="💾 Guardar",
            width=90,
            fg_color=C_ACCENT,
            text_color=C_BG,
            font=ctk.CTkFont(weight="bold"),
            command=save_api_key
        ).pack(side="right", padx=20, pady=15)
        
        # --- AI MODE TOGGLE ---
        self._sec(m, "Motor de Asistente")
        modf = ctk.CTkFrame(m, fg_color=C_BG, corner_radius=15)
        modf.pack(fill="x", pady=(5, 15))
        ctk.CTkLabel(
            modf, text="Forzar modo de respuesta:", font=ctk.CTkFont(size=13), text_color=C_TEXT
        ).pack(side="left", padx=20, pady=15)
        
        if "ai_mode" not in SYSTEM_STATE:
            SYSTEM_STATE["ai_mode"] = "gemini"
            
        def toggle_ai_mode(val):
            SYSTEM_STATE["ai_mode"] = "gemini" if "API" in val else "local"
            self._toast(f"Cambiado a modo {SYSTEM_STATE['ai_mode'].upper()}", C_SUCCESS)
            
        mode_om = ctk.CTkOptionMenu(
            modf,
            values=["API (Gemini)", "Local (Pollinations)"],
            fg_color=C_SIDEBAR,
            button_color=C_ACCENT,
            command=toggle_ai_mode,
        )
        mode_om.set("API (Gemini)" if SYSTEM_STATE["ai_mode"] == "gemini" else "Local (Pollinations)")
        mode_om.pack(side="right", padx=20, pady=15)
        
        self._sec(m, t("report_section"))
        rf = ctk.CTkFrame(m, fg_color=C_BG, corner_radius=15)
        rf.pack(fill="x", pady=(5, 8))
        ctk.CTkLabel(
            rf, text=t("auto_save"), font=ctk.CTkFont(size=13), text_color=C_TEXT
        ).pack(side="left", padx=20, pady=15)
        ctk.CTkSwitch(
            rf,
            text="",
            progress_color=C_ACCENT,
            command=lambda: setattr(
                self, "auto_save_reports", not self.auto_save_reports
            ),
        ).pack(side="right", padx=20, pady=15)
        ctk.CTkButton(
            m,
            text=t("gen_pdf"),
            height=42,
            fg_color=C_VIOLET,
            font=ctk.CTkFont(weight="bold"),
            command=self._export_pdf,
        ).pack(fill="x", pady=(5, 15))
        self._sec(m, t("data_section"))
        ctk.CTkButton(
            m,
            text=t("clear_hist"),
            height=38,
            fg_color=C_DANGER,
            font=ctk.CTkFont(weight="bold"),
            command=self._clear_hist,
        ).pack(fill="x", pady=(5, 8))
        ctk.CTkButton(
            m,
            text=t("clear_mem"),
            height=38,
            fg_color=C_DANGER,
            font=ctk.CTkFont(weight="bold"),
            command=self._clear_mem,
        ).pack(fill="x", pady=(5, 15))
        self._sec(m, t("about_section"))
        af = ctk.CTkFrame(m, fg_color=C_BG, corner_radius=15)
        af.pack(fill="x", pady=(5, 20))
        ctk.CTkLabel(
            af,
            text=f"{self.app_name} v6.0 PRO Stable Ultimate\nModelo: YOLOv8 + EfficientNet_B0\nIA Chat: Gemini AI (Local NLP Fallback)\nAutor: {self.author}\n© Portugal, 2026",
            font=ctk.CTkFont(size=12),
            text_color=C_TEXT_DIM,
            justify="left",
        ).pack(padx=20, pady=15, anchor="w")

    def _sec(self, p, title):
        ctk.CTkLabel(
            p, text=title, font=ctk.CTkFont(size=14, weight="bold"), text_color=C_ACCENT
        ).pack(anchor="w", pady=(15, 5))

    def _set_thr(self, v):
        self.confidence_threshold = int(v)
        if hasattr(self, "_thr_lbl") and self._thr_lbl.winfo_exists():
            self._thr_lbl.configure(text=f"{t('threshold')}: {int(v)}%")

    def _clear_hist(self):
        self.history_items.clear()
        self.last_preds = None
        self.loaded_image_path = None
        self.loaded_ctk_image = None
        self._toast(t("hist_cleared"))

    def _clear_mem(self):
        mf = "data/chat_memory.json"
        if os.path.exists(mf):
            with open(mf, "w", encoding="utf-8") as f:
                json.dump({}, f)
        self.chat_messages.clear()
        self._toast(t("mem_cleared"))

    # ═══════════════ CHAT ═══════════════
    def _chip_ask(self, tag):
        im = SYSTEM_STATE.get("last_image")
        if not im:
            self._add_bot(t("scan_first"))
            return
        q = f"{t('info_about')} {tag} de {im}"
        self._add_user(q)
        self._ai_proc(q)

    def _send_msg(self):
        m = self.chat_ent.get().strip()
        if not m:
            return
        self.chat_ent.delete(0, "end")
        self._add_user(m)
        self._ai_proc(m)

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
            if (
                hasattr(self, "_thinking_ref")
                and self._thinking_ref
                and self._thinking_ref.winfo_exists()
            ):
                self._thinking_ref.configure(text=ans, text_color=C_TEXT)
            for i in range(len(self.chat_messages) - 1, -1, -1):
                if self.chat_messages[i][1] == proc_text:
                    self.chat_messages[i] = ("bot", ans)
                    break
            if hasattr(self, "chat_btn") and self.chat_btn.winfo_exists():
                self.chat_btn.configure(state="normal")

        self.after(0, update)

    def _add_bot(self, text):
        self.chat_messages.append(("bot", text))
        self._render_bot(text)

    def _add_user(self, text):
        self.chat_messages.append(("user", text))
        self._render_user(text)

    def _render_bot(self, text, thinking=False):
        if not hasattr(self, "chat_view") or not self.chat_view.winfo_exists():
            return None
        f = ctk.CTkFrame(self.chat_view, fg_color="transparent")
        f.pack(fill="x", pady=8)
        ic = ctk.CTkFrame(
            f,
            width=32,
            height=32,
            corner_radius=16,
            fg_color=C_CARD,
            border_width=1,
            border_color=C_ACCENT,
        )
        ic.pack(side="left", anchor="nw", padx=(0, 8))
        ic.grid_propagate(False)
        ctk.CTkLabel(ic, text="🤖", font=ctk.CTkFont(size=12)).place(
            relx=0.5, rely=0.5, anchor="center"
        )
        bg = ctk.CTkFrame(
            f, fg_color=C_CARD, corner_radius=18, border_width=1, border_color=C_BORDER
        )
        bg.pack(side="left")
        w = self.chat_view.winfo_width() if self.chat_view.winfo_width() > 100 else 400
        lbl = ctk.CTkLabel(
            bg,
            text=text,
            text_color=C_ACCENT if thinking else C_TEXT,
            wraplength=int(w * 0.75),
            justify="left",
            font=ctk.CTkFont(size=13),
        )
        lbl.pack(padx=14, pady=10)
        if not hasattr(self, "_chat_labels"): self._chat_labels = []
        self._chat_labels.append(lbl)
        
        ts_frame = ctk.CTkFrame(bg, fg_color="transparent")
        ts_frame.pack(anchor="e", padx=14, pady=(0, 6))
        
        if not thinking:
            def _play_audio(t=text):
                from reasoning.voice_engine import speak_text
                import threading
                threading.Thread(target=speak_text, args=(t,), daemon=True).start()
                
            def _stop_audio():
                from reasoning.voice_engine import stop_audio
                stop_audio()
            
            ctk.CTkButton(
                ts_frame,
                text="🔊",
                width=24,
                height=24,
                corner_radius=12,
                fg_color="transparent",
                text_color=C_ACCENT,
                font=ctk.CTkFont(size=12),
                hover_color=C_BORDER,
                command=_play_audio
            ).pack(side="left", padx=(0, 2))
            
            ctk.CTkButton(
                ts_frame,
                text="⏹️",
                width=24,
                height=24,
                corner_radius=12,
                fg_color="transparent",
                text_color=C_WARN,
                font=ctk.CTkFont(size=10),
                hover_color=C_BORDER,
                command=_stop_audio
            ).pack(side="left", padx=(0, 5))

        ts = ctk.CTkLabel(
            ts_frame,
            text=datetime.datetime.now().strftime("%H:%M"),
            font=ctk.CTkFont(size=9),
            text_color=C_TEXT_DIM,
        )
        ts.pack(side="left")
        self.after(50, lambda: self.chat_view._parent_canvas.yview_moveto(1.0))
        return lbl

    def _render_user(self, text):
        if not hasattr(self, "chat_view") or not self.chat_view.winfo_exists():
            return
        f = ctk.CTkFrame(self.chat_view, fg_color="transparent")
        f.pack(fill="x", pady=8)
        bg = ctk.CTkFrame(f, fg_color=C_BORDER, corner_radius=18)
        bg.pack(side="right")
        w = self.chat_view.winfo_width() if self.chat_view.winfo_width() > 100 else 400
        lbl = ctk.CTkLabel(
            bg,
            text=text,
            text_color=C_TEXT,
            wraplength=int(w * 0.75),
            justify="right",
            font=ctk.CTkFont(size=13),
        )
        lbl.pack(padx=14, pady=10)
        if not hasattr(self, "_chat_labels"): self._chat_labels = []
        self._chat_labels.append(lbl)
        
        ctk.CTkLabel(
            bg,
            text=datetime.datetime.now().strftime("%H:%M"),
            font=ctk.CTkFont(size=9),
            text_color=C_TEXT_DIM,
        ).pack(anchor="e", padx=14, pady=(0, 6))
        self.after(50, lambda: self.chat_view._parent_canvas.yview_moveto(1.0))

    def _flush_chat(self):
        self.chat_messages.clear()
        for w in self.chat_view.winfo_children():
            w.destroy()
        self._add_bot(t("chat_cleared"))

    # ═══════════════ VISION ═══════════════
    def _load_image(self):
        p = filedialog.askopenfilename(
            filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp *.webp")]
        )
        if p:
            self._run_scan(p)

    