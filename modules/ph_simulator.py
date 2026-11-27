"""
ChemLab – pH Simulator  (Animated Premium UI)
"""
import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import math

from utils.theme import *
from utils.chemistry_engine import ph_to_h_concentration, classify_ph, ph_color
from utils.storage import log_experiment
from utils.validators import validate_ph
from utils.animations import TypewriterLabel, ParticleField

SAMPLES = {
    "Battery Acid":        0.5,
    "Stomach Acid":        1.5,
    "Lemon Juice":         2.3,
    "Vinegar":             3.0,
    "Coffee":              5.0,
    "Pure Water (25 C)":   7.0,
    "Blood":               7.4,
    "Sea Water":           8.1,
    "Soap Solution":       9.5,
    "Milk of Magnesia":   10.5,
    "Household Ammonia":  11.5,
    "Bleach Solution":    12.5,
}

_BF = (FONT_FAMILY, 11, "bold")
_NF = (FONT_FAMILY, 11)


class PHSimulatorPage(ctk.CTkFrame):
    def __init__(self, parent, navigate_callback):
        super().__init__(parent, fg_color=BG_DARK)
        self.navigate = navigate_callback
        self._ph_history  = []
        self._marker_x    = None   # current animated marker x
        self._marker_target = None
        self._ind_pulse_t = 0
        self._current_ph  = None
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color=CU_NAVY, corner_radius=0, height=50)
        hdr.pack(fill="x"); hdr.pack_propagate(False)
        self._hdr_c = tk.Canvas(hdr, bg=CU_NAVY, highlightthickness=0, height=50)
        self._hdr_c.pack(fill="both", expand=True)
        self._hdr_t = 0
        self._animate_hdr()

        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=12, pady=10)
        content.columnconfigure(0, weight=0, minsize=300)
        content.columnconfigure(1, weight=1)
        content.rowconfigure(0, weight=1)

        left = ctk.CTkScrollableFrame(content, fg_color=BG_CARD, corner_radius=CORNER,
                                      border_color=BORDER, border_width=1, width=280)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self._build_controls(left)

        right = ctk.CTkFrame(content, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew")
        right.rowconfigure(0, weight=2); right.rowconfigure(1, weight=1)
        right.columnconfigure(0, weight=1)

        viz = ctk.CTkFrame(right, fg_color=BG_CARD, corner_radius=CORNER,
                           border_color=BORDER, border_width=1)
        viz.grid(row=0, column=0, sticky="nsew", pady=(0, 6))
        self._build_visualisation(viz)

        graph = ctk.CTkFrame(right, fg_color=BG_CARD, corner_radius=CORNER,
                             border_color=BORDER, border_width=1)
        graph.grid(row=1, column=0, sticky="nsew")
        self._build_graph_panel(graph)

    def _animate_hdr(self):
        try:
            if not self.winfo_exists():
                return
        except Exception:
            return
        c = self._hdr_c
        c.delete("all")
        W = c.winfo_width() or 900; H = 50
        t = self._hdr_t

        # Animated pH colour wave across header
        for x in range(0, W, 4):
            ph_v = (x / W) * 14
            col  = ph_color(ph_v)
            brightness = 0.15 + 0.05 * math.sin(t * 0.05 + x * 0.01)
            # darken the colour
            try:
                r = int(int(col[1:3],16) * brightness)
                g = int(int(col[3:5],16) * brightness)
                b = int(int(col[5:7],16) * brightness)
                dc = f"#{r:02x}{g:02x}{b:02x}"
            except Exception:
                dc = "#001122"
            c.create_rectangle(x, 0, x+4, H, fill=dc, outline="")

        c.create_text(22, H//2, text="pH Simulator",
                      font=("Segoe UI", 16, "bold"),
                      fill=CU_GOLD_LIGHT, anchor="w")
        c.create_text(200, H//2,
                      text="⚠  Sample values are illustrative typical ranges",
                      font=("Segoe UI", 9), fill=CU_WHITE, anchor="w")
        self._hdr_t += 1
        self.after(50, self._animate_hdr)

    def _build_controls(self, parent):
        ctk.CTkLabel(parent, text="pH Input", font=FONT_H3,
                     text_color=ACCENT).pack(anchor="w", padx=12, pady=(14, 2))
        ctk.CTkFrame(parent, fg_color=BORDER, height=1).pack(fill="x", padx=12)

        ctk.CTkLabel(parent, text="Enter pH value (0 - 14):",
                     font=FONT_BODY, text_color=TEXT_SECONDARY).pack(anchor="w", padx=12, pady=4)
        self._ph_entry = ctk.CTkEntry(parent, placeholder_text="e.g. 7.0",
                                      **ENTRY_STYLE, width=260, height=34, font=FONT_BODY)
        self._ph_entry.pack(padx=12, pady=4)
        self._ph_entry.insert(0, "7.0")
        self._ph_entry.bind("<Return>", lambda e: self._analyse())

        ctk.CTkButton(parent, text="🔬  Analyse pH",
                      command=self._analyse,
                      **BTN_PRIMARY, font=_BF, height=36, width=260).pack(padx=12, pady=6)

        ctk.CTkFrame(parent, fg_color=BORDER, height=1).pack(fill="x", padx=12, pady=4)
        ctk.CTkLabel(parent, text="Quick Presets",
                     font=FONT_H3, text_color=ACCENT).pack(anchor="w", padx=12, pady=(4, 2))
        ctk.CTkLabel(parent, text="Typical ranges — actual values vary.",
                     font=FONT_SMALL, text_color=ACCENT_YELLOW,
                     justify="left").pack(anchor="w", padx=12)

        for name, ph in SAMPLES.items():
            row = tk.Frame(parent, bg=BG_CARD2, cursor="hand2")
            row.pack(fill="x", padx=12, pady=2)
            col = ph_color(ph)
            # Coloured left strip
            tk.Frame(row, bg=col, width=4).pack(side="left", fill="y")
            tk.Label(row, text=name, font=("Segoe UI", 10),
                     fg=TEXT_PRIMARY, bg=BG_CARD2,
                     anchor="w").pack(side="left", padx=6, pady=4, fill="x", expand=True)
            tk.Label(row, text=f"pH {ph}", font=("Consolas", 9),
                     fg=col, bg=BG_CARD2).pack(side="right", padx=8)
            for w in [row] + row.winfo_children():
                w.bind("<Button-1>", lambda e, _p=ph, _n=name: self._load_preset(_p, _n))

        ctk.CTkFrame(parent, fg_color=BORDER, height=1).pack(fill="x", padx=12, pady=4)
        ctk.CTkButton(parent, text="📊  Add to History Graph",
                      command=self._add_to_history,
                      **BTN_SECONDARY, font=_NF, height=36, width=260).pack(padx=12, pady=4)
        ctk.CTkButton(parent, text="🗑  Clear History",
                      command=self._clear_history,
                      **BTN_DANGER, font=_BF, height=36, width=260).pack(padx=12, pady=2)

    def _build_visualisation(self, parent):
        ctk.CTkLabel(parent, text="pH Visualisation",
                     font=FONT_H3, text_color=ACCENT).pack(anchor="w", padx=16, pady=(10, 4))

        # pH scale — gradient canvas
        self._scale_canvas = tk.Canvas(parent, height=72, bg=BG_DARK,
                                       highlightthickness=0)
        self._scale_canvas.pack(fill="x", padx=16, pady=4)
        self._scale_canvas.bind("<Configure>", lambda e: self._draw_scale())
        self.after(100, self._draw_scale)

        # Big indicator circle + info
        ind_row = ctk.CTkFrame(parent, fg_color="transparent")
        ind_row.pack(fill="x", padx=16, pady=8)

        # Animated indicator orb
        self._ind_canvas = tk.Canvas(ind_row, width=90, height=90,
                                     bg=BG_DARK, highlightthickness=0)
        self._ind_canvas.pack(side="left", padx=(0, 16))
        self._current_ind_color = "#FFFFFF"
        self._ind_pulse_t = 0
        self._animate_indicator()

        info = ctk.CTkFrame(ind_row, fg_color=BG_CARD2, corner_radius=10)
        info.pack(side="left", fill="both", expand=True, padx=4)
        self._ph_display = ctk.CTkLabel(info, text="pH = —",
                                        font=(FONT_FAMILY, 28, "bold"),
                                        text_color=ACCENT)
        self._ph_display.pack(pady=(12, 2))
        self._classification = TypewriterLabel(info, text="Enter a pH value",
                                               font=(FONT_FAMILY, 14, "bold"),
                                               text_color=TEXT_SECONDARY,
                                               fg_color="transparent")
        self._classification.pack()
        self._h_conc = ctk.CTkLabel(info, text="[H+] = —",
                                    font=FONT_MONO_SM, text_color=TEXT_SECONDARY)
        self._h_conc.pack(pady=(2, 12))

        # Explanation box
        ctk.CTkLabel(parent, text="Scientific Explanation",
                     font=FONT_H3, text_color=ACCENT).pack(anchor="w", padx=16, pady=(4, 0))
        self._explanation = ctk.CTkTextbox(parent, height=100, font=FONT_BODY,
                                           fg_color=BG_INPUT, text_color=TEXT_INPUT,
                                           border_color=BORDER, border_width=1, corner_radius=6)
        self._explanation.pack(fill="x", padx=16, pady=(4, 12))
        self._explanation.insert("end",
            "pH = -log10[H+]  where [H+] is the hydrogen ion concentration.\n\n"
            "• pH < 7  → Acidic  (more H+ than OH-)\n"
            "• pH = 7  → Neutral  (pure water at 25 C)\n"
            "• pH > 7  → Basic/Alkaline\n\n"
            "The scale is logarithmic: each unit = 10x change in [H+].")
        self._explanation.configure(state="disabled")

    def _draw_scale(self, marker_ph=None):
        if marker_ph is None:
            marker_ph = self._current_ph
        c = self._scale_canvas
        c.update_idletasks()
        W = c.winfo_width() or 600
        c.delete("all")

        # Smooth gradient bar
        for i in range(W):
            ph_v = (i / W) * 14
            col  = ph_color(ph_v)
            c.create_line(i, 8, i, 44, fill=col)

        # Rounded frame on top
        c.create_rectangle(0, 8, W, 44, outline=BORDER, width=1, fill="")

        # pH number labels
        for i in range(15):
            x = int((i / 14) * W)
            c.create_line(x, 44, x, 50, fill=CU_GREY, width=1)
            c.create_text(x, 58, text=str(i), fill=CU_GREY,
                          font=("Consolas", 8))

        # Gradient label text
        c.create_text(W * 0.07, 3, text="ACID",     fill="#FF4444",
                      font=(FONT_FAMILY, 7, "bold"), anchor="w")
        c.create_text(W * 0.46, 3, text="NEUTRAL",  fill="#AAAA00",
                      font=(FONT_FAMILY, 7, "bold"))
        c.create_text(W * 0.80, 3, text="ALKALINE", fill="#4488FF",
                      font=(FONT_FAMILY, 7, "bold"))

        # Animated sliding marker
        if marker_ph is not None:
            target_x = (marker_ph / 14) * W
            if self._marker_x is None:
                self._marker_x = target_x
            else:
                self._marker_x += (target_x - self._marker_x) * 0.15

            mx = self._marker_x
            # Glow line
            col = ph_color(marker_ph)
            c.create_line(mx, 5, mx, 48, fill="white", width=3)
            c.create_line(mx, 5, mx, 48, fill=col, width=1)
            # Triangle pointer
            c.create_polygon(mx-6, 46, mx+6, 46, mx, 56,
                             fill="white", outline=col, width=1)

    def _animate_indicator(self):
        try:
            if not self.winfo_exists():
                return
        except Exception:
            return
        c = self._ind_canvas
        c.delete("all")
        t = self._ind_pulse_t
        col = self._current_ind_color

        # Multi-ring glow
        for i in range(3):
            r = 42 - i * 6
            v_pulse = abs(math.sin(t * 0.08 + i * 0.5))
            try:
                cr = int(int(col[1:3], 16) * v_pulse * 0.5)
                cg = int(int(col[3:5], 16) * v_pulse * 0.5)
                cb = int(int(col[5:7], 16) * v_pulse * 0.5)
                ring_col = f"#{cr:02x}{cg:02x}{cb:02x}"
            except Exception:
                ring_col = "#002244"
            c.create_oval(45-r, 45-r, 45+r, 45+r,
                          fill=ring_col, outline="")

        # Main orb
        c.create_oval(10, 10, 80, 80, fill=col, outline="white", width=1)
        # Shine
        c.create_oval(18, 16, 36, 30, fill="white", outline="", stipple="gray50")

        self._ind_pulse_t += 1
        self.after(40, self._animate_indicator)

    def _build_graph_panel(self, parent):
        ctk.CTkLabel(parent, text="pH History Chart",
                     font=FONT_H3, text_color=ACCENT).pack(anchor="w", padx=16, pady=(10, 0))
        self._fig, self._ax = plt.subplots(figsize=(5, 2.2))
        self._fig.patch.set_facecolor(BG_CARD)
        self._ax.set_facecolor(BG_CARD)
        for sp in self._ax.spines.values(): sp.set_edgecolor(BORDER)
        self._ax.tick_params(colors=TEXT_SECONDARY, labelsize=8)
        self._ax.set_ylabel("pH", color=TEXT_SECONDARY, fontsize=8)
        self._ax.set_title("pH Comparison", color=ACCENT, fontsize=9)
        self._ax.set_ylim(0, 14)
        self._ax.axhline(7, color=ACCENT_YELLOW, linestyle='--', linewidth=0.8, alpha=0.6)
        self._fig.tight_layout(pad=0.5)
        self._mpl_canvas = FigureCanvasTkAgg(self._fig, master=parent)
        self._mpl_canvas.draw()
        self._mpl_canvas.get_tk_widget().pack(fill="both", expand=True, padx=8, pady=(4, 10))

    # ── actions ───────────────────────────────────────────────────────────────
    def _load_preset(self, ph, name):
        self._ph_entry.delete(0, "end")
        self._ph_entry.insert(0, str(ph))
        self._analyse(label=name)

    def _analyse(self, label=None):
        try:
            ph = validate_ph(self._ph_entry.get())
        except ValueError as e:
            messagebox.showerror("Input Error", str(e)); return

        h_conc         = ph_to_h_concentration(ph)
        classification = classify_ph(ph)
        col            = ph_color(ph)
        self._current_ph = ph

        # Update scale with animated marker
        self._draw_scale(marker_ph=ph)
        self._animate_scale_marker(ph)

        # Update indicator orb with colour transition
        self._current_ind_color = col
        self._ph_display.configure(text=f"pH = {ph:.2f}", text_color=col)

        class_color = {"Acidic": ACCENT_RED, "Neutral": ACCENT_GREEN,
                       "Basic": "#4488FF"}.get(classification, ACCENT)
        self._classification.animate(classification, speed_ms=40)
        self._classification.configure(text_color=class_color)
        self._h_conc.configure(
            text=f"[H+] ~ {h_conc:.2e} mol/L  (idealised 25C)")

        if ph < 3:   detail = "Strongly acidic. High H+ concentration."
        elif ph < 6: detail = "Weakly to moderately acidic."
        elif ph < 6.9: detail = "Mildly acidic, close to neutral."
        elif ph < 7.1: detail = "Neutral — equal H+ and OH- ions."
        elif ph < 10:  detail = "Basic (alkaline) solution. OH- ions dominate."
        else:          detail = "Strongly basic. High OH- concentration."

        exp = (f"pH = {ph:.2f}  ->  {classification}\n"
               f"[H+] = 10^(-{ph:.2f}) = {h_conc:.3e} mol/L\n"
               f"[OH-] = 10^(-{14-ph:.2f}) = {10**(-(14-ph)):.3e} mol/L\n\n"
               f"{detail}\n\n"
               "Note: Theoretical values for idealised model at 25 C.")
        self._explanation.configure(state="normal")
        self._explanation.delete("1.0", "end")
        self._explanation.insert("end", exp)
        self._explanation.configure(state="disabled")

        name = label or f"pH {ph:.2f}"
        self._ph_history.append((name, ph, col))
        self._update_history_graph()
        log_experiment("pH Simulator", name, {"pH": ph},
                       f"pH={ph:.2f}, [H+]={h_conc:.2e}, {classification}")

    def _animate_scale_marker(self, target_ph, steps=15):
        """Smooth marker slide."""
        def _step(i):
            try:
                if not self.winfo_exists():
                    return
            except Exception:
                return
            self._draw_scale(marker_ph=target_ph)
            if i < steps:
                self.after(20, lambda: _step(i + 1))
        _step(0)

    def _add_to_history(self):
        try:
            ph = validate_ph(self._ph_entry.get())
        except ValueError as e:
            messagebox.showerror("Input Error", str(e)); return
        self._ph_history.append((f"pH {ph:.1f}", ph, ph_color(ph)))
        self._update_history_graph()

    def _update_history_graph(self):
        if not self._ph_history: return
        self._ax.cla()
        self._ax.set_facecolor(BG_CARD)
        for sp in self._ax.spines.values(): sp.set_edgecolor(BORDER)
        self._ax.tick_params(colors=TEXT_SECONDARY, labelsize=7)
        self._ax.set_ylabel("pH", color=TEXT_SECONDARY, fontsize=8)
        self._ax.set_title("pH Comparison", color=ACCENT, fontsize=9)
        self._ax.set_ylim(0, 14)
        self._ax.axhline(7, color=ACCENT_YELLOW, linestyle='--', linewidth=0.8, alpha=0.6)
        recent = self._ph_history[-10:]
        names  = [h[0] for h in recent]
        phs    = [h[1] for h in recent]
        colors = [h[2] for h in recent]
        bars   = self._ax.bar(range(len(names)), phs, color=colors,
                              alpha=0.85, edgecolor=BORDER)
        self._ax.set_xticks(range(len(names)))
        self._ax.set_xticklabels(names, rotation=30, ha="right",
                                 fontsize=6, color=TEXT_SECONDARY)
        self._fig.tight_layout(pad=0.5)
        self._mpl_canvas.draw()

    def _clear_history(self):
        self._ph_history.clear()
        self._ax.cla()
        self._ax.set_facecolor(BG_CARD); self._ax.set_ylim(0, 14)
        self._ax.axhline(7, color=ACCENT_YELLOW, linestyle='--', linewidth=0.8, alpha=0.6)
        self._ax.set_title("pH Comparison", color=ACCENT, fontsize=9)
        self._mpl_canvas.draw()
