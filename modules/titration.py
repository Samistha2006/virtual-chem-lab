"""
ChemLab - Acid-Base Titration Module - Premium Edition
"""
import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import numpy as np
import random
import math

from utils.theme import *
from utils.chemistry_engine import (
    titration_endpoint_volume, calculate_unknown_concentration,
    titration_curve_points, _strong_acid_base_ph
)
from utils.storage import log_experiment
from utils.validators import validate_positive_float
from utils.animations import FlaskAnimation, BubbleCanvas

INDICATORS = {
    "Phenolphthalein":     {"range": (8.2, 10.0), "acid_color": "#FAFAFA",   "base_color": "#FF69B4"},
    "Methyl Orange":       {"range": (3.1, 4.4),  "acid_color": "#FF4500",   "base_color": "#FFD700"},
    "Methyl Red":          {"range": (4.4, 6.2),  "acid_color": "#FF0000",   "base_color": "#FFFF00"},
    "Litmus":              {"range": (5.0, 8.0),  "acid_color": "#FF0000",   "base_color": "#0000FF"},
    "Universal Indicator": {"range": (4.0, 10.0), "acid_color": "#FF4500",   "base_color": "#6A0DAD"},
}
ACIDS = ["HCl (Hydrochloric acid)", "H2SO4 (Sulfuric acid)", "CH3COOH (Acetic acid)", "HNO3 (Nitric acid)"]
BASES = ["NaOH (Sodium hydroxide)", "KOH (Potassium hydroxide)", "Ca(OH)2 (Calcium hydroxide)", "NH3 (Ammonia)"]
ACID_VAL = {"HCl (Hydrochloric acid)": 1, "H2SO4 (Sulfuric acid)": 2,
            "CH3COOH (Acetic acid)": 1,  "HNO3 (Nitric acid)": 1}
BASE_VAL = {"NaOH (Sodium hydroxide)": 1, "KOH (Potassium hydroxide)": 1,
            "Ca(OH)2 (Calcium hydroxide)": 2, "NH3 (Ammonia)": 1}

_BF = (FONT_FAMILY, 11, "bold")
_NF = (FONT_FAMILY, 11)


class TitrationPage(ctk.CTkFrame):
    def __init__(self, parent, navigate_callback):
        super().__init__(parent, fg_color=BG_DARK)
        self.navigate = navigate_callback
        self._vol_added = 0.0
        self._running = False
        self._titration_data = []
        self._fig = self._ax = self._mpl_canvas = None
        self._anim_widgets = []
        self._drop_y = -10
        self._drop_active = False
        self._current_flask_color = "#1A3A6C"
        self._stirrer_angle = 0
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color=CU_NAVY, corner_radius=0, height=50)
        hdr.pack(fill="x"); hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text="Acid-Base Titration Lab",
                     font=FONT_H2, text_color=CU_GOLD_LIGHT).pack(side="left", padx=20, pady=8)
        ctk.CTkLabel(hdr, text="Simulation Model - values are educational approximations",
                     font=FONT_SMALL, text_color=CU_WHITE).pack(side="right", padx=20)

        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=12, pady=10)
        content.columnconfigure(0, weight=0, minsize=320)
        content.columnconfigure(1, weight=1)
        content.rowconfigure(0, weight=1)

        left = ctk.CTkScrollableFrame(content, fg_color=BG_CARD, corner_radius=CORNER,
                                      border_color=BORDER, border_width=1, width=300)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self._build_controls(left)

        right = ctk.CTkFrame(content, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew")
        right.rowconfigure(0, weight=1); right.rowconfigure(1, weight=1)
        right.columnconfigure(0, weight=1)

        apparatus_card = ctk.CTkFrame(right, fg_color=BG_CARD, corner_radius=CORNER,
                                      border_color=BORDER, border_width=1)
        apparatus_card.grid(row=0, column=0, sticky="nsew", pady=(0, 6))
        apparatus_card.rowconfigure(0, weight=1); apparatus_card.columnconfigure(0, weight=1)
        self._build_apparatus(apparatus_card)

        curve_card = ctk.CTkFrame(right, fg_color=BG_CARD, corner_radius=CORNER,
                                  border_color=BORDER, border_width=1)
        curve_card.grid(row=1, column=0, sticky="nsew")
        self._build_curve_panel(curve_card)

    def _build_controls(self, parent):
        p = {"padx": 12}
        def _lbl(text): ctk.CTkLabel(parent, text=text, font=FONT_BODY,
                                     text_color=TEXT_SECONDARY).pack(anchor="w", padx=12, pady=4)
        def _sep():     ctk.CTkFrame(parent, fg_color=BORDER, height=1).pack(fill="x", padx=12)

        ctk.CTkLabel(parent, text="Experiment Setup", font=FONT_H3,
                     text_color=ACCENT).pack(anchor="w", padx=12, pady=(14, 2))
        _sep()

        _lbl("Acid (in flask):")
        self._acid_var = ctk.StringVar(value=ACIDS[0])
        ctk.CTkComboBox(parent, values=ACIDS, variable=self._acid_var,
                        fg_color=BG_INPUT, button_color=ACCENT, border_color=BORDER,
                        dropdown_fg_color=CU_WHITE, text_color=TEXT_INPUT,
                        font=FONT_BODY, width=280).pack(**p)

        _lbl("Acid Volume (mL):")
        self._v_acid = ctk.CTkEntry(parent, placeholder_text="e.g. 25.0",
                                    **ENTRY_STYLE, width=280, height=34, font=FONT_BODY)
        self._v_acid.pack(**p); self._v_acid.insert(0, "25.0")

        _lbl("Acid Concentration (mol/L):")
        self._m_acid = ctk.CTkEntry(parent, placeholder_text="e.g. 0.1",
                                    **ENTRY_STYLE, width=280, height=34, font=FONT_BODY)
        self._m_acid.pack(**p); self._m_acid.insert(0, "0.1")

        _sep()
        _lbl("Base (in burette):")
        self._base_var = ctk.StringVar(value=BASES[0])
        ctk.CTkComboBox(parent, values=BASES, variable=self._base_var,
                        fg_color=BG_INPUT, button_color=ACCENT, border_color=BORDER,
                        dropdown_fg_color=CU_WHITE, text_color=TEXT_INPUT,
                        font=FONT_BODY, width=280).pack(**p)

        _lbl("Base Concentration (mol/L):")
        self._m_base = ctk.CTkEntry(parent, placeholder_text="e.g. 0.1",
                                    **ENTRY_STYLE, width=280, height=34, font=FONT_BODY)
        self._m_base.pack(**p); self._m_base.insert(0, "0.1")

        _sep()
        _lbl("Indicator:")
        self._ind_var = ctk.StringVar(value="Phenolphthalein")
        ctk.CTkComboBox(parent, values=list(INDICATORS.keys()), variable=self._ind_var,
                        fg_color=BG_INPUT, button_color=ACCENT, border_color=BORDER,
                        dropdown_fg_color=CU_WHITE, text_color=TEXT_INPUT,
                        font=FONT_BODY, width=280).pack(**p)

        _lbl("Titrant Volume per Drop (mL):")
        self._drop_var = ctk.StringVar(value="1.0")
        ctk.CTkSegmentedButton(parent, values=["0.5", "1.0", "2.0", "5.0"],
                               variable=self._drop_var,
                               fg_color=BG_CARD2, selected_color=ACCENT,
                               selected_hover_color=ACCENT2,
                               unselected_color=BG_CARD2,
                               text_color=TEXT_PRIMARY,
                               font=FONT_SMALL, width=280).pack(**p)

        _sep()
        ctk.CTkButton(parent, text="Add Titrant Drop",
                      command=self._add_drop,
                      **BTN_PRIMARY, font=_BF, height=36, width=280).pack(**p, pady=4)
        ctk.CTkButton(parent, text="Run Auto-Titration",
                      command=self._auto_titrate,
                      fg_color=ACCENT_GREEN, hover_color="#00CC7A",
                      text_color=BG_DARK, corner_radius=8,
                      font=_BF, height=36, width=280).pack(**p, pady=2)
        ctk.CTkButton(parent, text="Reset Experiment",
                      command=self._reset,
                      **BTN_DANGER, font=_BF, height=36, width=280).pack(**p, pady=2)
        ctk.CTkButton(parent, text="Show Full Curve",
                      command=self._show_full_curve,
                      **BTN_SECONDARY, font=_NF, height=36, width=280).pack(**p, pady=2)

        _sep()
        ctk.CTkLabel(parent, text="Results", font=FONT_H3, text_color=ACCENT).pack(anchor="w", **p)
        self._result_text = ctk.CTkTextbox(parent, height=180, font=FONT_MONO_SM,
                                           fg_color=BG_INPUT, text_color=ACCENT_GREEN,
                                           border_color=BORDER, border_width=1, corner_radius=6)
        self._result_text.pack(**p, fill="x")
        self._result_text.insert("end", "Results will appear here after adding titrant.\n")
        self._result_text.configure(state="disabled")

    def _build_apparatus(self, parent):
        ctk.CTkLabel(parent, text="Virtual Apparatus",
                     font=FONT_H3, text_color=ACCENT).pack(anchor="w", padx=16, pady=(10, 0))

        # Container for the overlapping bubble bg + apparatus canvas
        self._apparatus_outer = tk.Frame(parent, bg=BG_DARK, height=240)
        self._apparatus_outer.pack(fill="x", padx=16, pady=8)
        self._apparatus_outer.pack_propagate(False)

        # Bubble background (slow, faint)
        self._bubble_bg = BubbleCanvas(self._apparatus_outer, bg=BG_DARK,
                                       num_bubbles=6, speed=120)
        self._bubble_bg.place(x=0, y=0, relwidth=1.0, relheight=1.0)
        self._anim_widgets.append(self._bubble_bg)

        # Apparatus overlay canvas
        self._apparatus_canvas = tk.Canvas(self._apparatus_outer, bg=BG_DARK,
                                           highlightthickness=0)
        self._apparatus_canvas.place(x=0, y=0, relwidth=1.0, relheight=1.0)

        # Flask animation placed inside outer
        self._flask_anim = FlaskAnimation(self._apparatus_outer, bg=BG_DARK,
                                          width=90, height=130)
        self._flask_anim.set_color(self._current_flask_color)
        self._flask_anim.set_level(0.6)
        self._anim_widgets.append(self._flask_anim)

        self.after(300, self._start_apparatus_anims)
        self.after(300, self._draw_apparatus_overlay)
        self._animate_stirrer()

        readings = ctk.CTkFrame(parent, fg_color=BG_CARD2, corner_radius=6)
        readings.pack(fill="x", padx=16, pady=(0, 6))
        readings.columnconfigure((0, 1, 2, 3), weight=1)

        self._vol_lbl    = self._stat_cell(readings, 0, "Volume Added", "0.00 mL")
        self._ph_lbl     = self._stat_cell(readings, 1, "Current pH", "-")
        self._ind_dot    = self._stat_cell(readings, 2, "Indicator", "O", is_dot=True)
        self._status_lbl = self._stat_cell(readings, 3, "Status", "Ready")

        ctk.CTkLabel(parent, text="Observation Log", font=FONT_SMALL,
                     text_color=TEXT_SECONDARY).pack(anchor="w", padx=16)
        self._obs_text = ctk.CTkTextbox(parent, height=70, font=FONT_MONO_SM,
                                        fg_color=BG_INPUT, text_color=TEXT_INPUT,
                                        border_color=BORDER, border_width=1, corner_radius=6)
        self._obs_text.pack(fill="x", padx=16, pady=(0, 10))
        self._obs_text.insert("end", "Configure parameters and click 'Add Titrant Drop'.\n")
        self._obs_text.configure(state="disabled")

    def _start_apparatus_anims(self):
        try:
            if not self.winfo_exists():
                return
        except Exception:
            return
        self._bubble_bg.start()
        self._flask_anim.start()
        # Position flask in outer frame
        self._apparatus_outer.update_idletasks()
        W = self._apparatus_outer.winfo_width() or 400
        self._flask_anim.place(x=W // 2 + 20, y=50)

    def _draw_apparatus_overlay(self):
        try:
            if not self.winfo_exists():
                return
        except Exception:
            return
        c = self._apparatus_canvas
        c.delete("all")
        c.update_idletasks()
        W = c.winfo_width() or 400
        H = c.winfo_height() or 240
        cx = W // 2 - 60

        # Burette
        c.create_rectangle(cx, 10, cx + 20, 160, fill="#0A1A40", outline=ACCENT, width=2)
        fill_h = max(5, int(140 * (1 - min(self._vol_added, 50) / 50)))
        c.create_rectangle(cx + 2, 12, cx + 18, 12 + fill_h, fill="#003399", outline="")
        for i in range(5):
            y = 20 + i * 28
            c.create_line(cx + 14, y, cx + 20, y, fill=ACCENT2, width=1)
            c.create_text(cx + 26, y, text=str(i * 5), fill=CU_GREY,
                          font=("Consolas", 7), anchor="w")
        # Burette tip
        c.create_line(cx + 10, 160, cx + 10, 180, fill=ACCENT, width=2)
        c.create_text(cx + 10, 6, text="Burette", fill=CU_GREY,
                      font=(FONT_FAMILY, 7), anchor="n")

        # Thermometer
        tx = cx - 24
        c.create_rectangle(tx, 20, tx + 8, 160, fill="#0A1030", outline=ACCENT2, width=1)
        c.create_oval(tx - 2, 155, tx + 10, 175, fill="#CC0000", outline=ACCENT2, width=1)
        therm_fill = int(130 * 0.5)
        c.create_rectangle(tx + 2, 160 - therm_fill, tx + 6, 160, fill="#CC0000", outline="")
        c.create_text(tx + 4, 16, text="T", fill=CU_GREY,
                      font=(FONT_FAMILY, 7), anchor="s")

        # Drop animation
        if self._drop_active and self._drop_y > 0:
            c.create_oval(cx + 7, self._drop_y, cx + 13, self._drop_y + 8,
                          fill=ACCENT2, outline="")

    def _animate_stirrer(self):
        try:
            if not self.winfo_exists():
                return
        except Exception:
            return
        c = self._apparatus_canvas
        c.delete("stirrer")
        c.update_idletasks()
        W = c.winfo_width() or 400
        cx = W // 2 + 60
        cy = 205
        angle = math.radians(self._stirrer_angle)
        length = 20
        x1 = cx + length * math.cos(angle)
        y1 = cy + length * math.sin(angle) * 0.3
        x2 = cx - length * math.cos(angle)
        y2 = cy - length * math.sin(angle) * 0.3
        c.create_line(x1, y1, x2, y2, fill=ACCENT_GREEN, width=3, tags="stirrer")
        self._stirrer_angle = (self._stirrer_angle + 8) % 360
        self.after(50, self._animate_stirrer)

    def _animate_drop(self, start_y, end_y):
        try:
            if not self.winfo_exists():
                return
        except Exception:
            return
        self._drop_active = True
        self._drop_y = start_y

        def _step():
            try:
                if not self.winfo_exists():
                    return
            except Exception:
                return
            if self._drop_y < end_y:
                self._drop_y += 8
                self._draw_apparatus_overlay()
                self.after(20, _step)
            else:
                self._drop_active = False
                self._drop_y = -10
                self._draw_apparatus_overlay()
        _step()

    def _stat_cell(self, parent, col, label, value, is_dot=False):
        f = ctk.CTkFrame(parent, fg_color="transparent")
        f.grid(row=0, column=col, padx=8, pady=6, sticky="nsew")
        ctk.CTkLabel(f, text=label, font=FONT_SMALL, text_color=TEXT_SECONDARY).pack()
        lbl = ctk.CTkLabel(f, text=value,
                           font=(FONT_FAMILY, 20) if is_dot else (FONT_FAMILY, 12, "bold"),
                           text_color="#FFFFFF" if is_dot else ACCENT)
        lbl.pack()
        return lbl

    def _build_curve_panel(self, parent):
        ctk.CTkLabel(parent, text="Live Titration Curve",
                     font=FONT_H3, text_color=ACCENT).pack(anchor="w", padx=16, pady=(10, 0))
        self._fig, self._ax = plt.subplots(figsize=(5, 2.8))
        self._fig.patch.set_facecolor(BG_CARD)
        self._ax.set_facecolor(BG_CARD)
        for sp in self._ax.spines.values(): sp.set_edgecolor(BORDER)
        self._ax.tick_params(colors=TEXT_SECONDARY, labelsize=8)
        self._ax.set_xlabel("Volume of Base Added (mL)", color=TEXT_SECONDARY, fontsize=8)
        self._ax.set_ylabel("pH", color=TEXT_SECONDARY, fontsize=8)
        self._ax.set_title("Titration Curve", color=ACCENT, fontsize=9)
        self._ax.set_ylim(0, 14)
        self._ax.axhline(7, color=ACCENT_YELLOW, linestyle='--', linewidth=0.8, alpha=0.5)
        self._fig.tight_layout(pad=0.5)
        self._mpl_canvas = FigureCanvasTkAgg(self._fig, master=parent)
        self._mpl_canvas.draw()
        self._mpl_canvas.get_tk_widget().pack(fill="both", expand=True, padx=8, pady=(4, 10))

    def _get_params(self):
        try:
            v_acid = validate_positive_float(self._v_acid.get(), "Acid Volume")
            m_acid = validate_positive_float(self._m_acid.get(), "Acid Concentration")
            m_base = validate_positive_float(self._m_base.get(), "Base Concentration")
        except ValueError as e:
            messagebox.showerror("Input Error", str(e)); return None
        return (v_acid, m_acid, m_base,
                self._acid_var.get(), self._base_var.get(),
                ACID_VAL.get(self._acid_var.get(), 1),
                BASE_VAL.get(self._base_var.get(), 1),
                float(self._drop_var.get()), self._ind_var.get())

    def _add_drop(self):
        params = self._get_params()
        if not params: return
        v_acid, m_acid, m_base, acid, base, a_val, b_val, drop, indicator = params
        self._vol_added += drop
        self._running = True
        ph = _strong_acid_base_ph(m_acid, v_acid, m_base, self._vol_added)
        v_eq = titration_endpoint_volume(m_acid, v_acid, m_base, a_val, b_val)
        self._titration_data.append((self._vol_added, ph))
        self._animate_drop(165, 220)
        self._update_display(ph, v_eq, m_acid, v_acid, m_base, acid, base, indicator, a_val, b_val)

    def _auto_titrate(self):
        params = self._get_params()
        if not params: return
        v_acid, m_acid, m_base, acid, base, a_val, b_val, _, indicator = params
        self._reset_state()
        v_eq = titration_endpoint_volume(m_acid, v_acid, m_base, a_val, b_val)
        total = v_eq * 1.5
        steps = max(int(total), 1)
        self._running = True

        def step(i):
            try:
                if not self.winfo_exists():
                    return
            except Exception:
                return
            if i > steps:
                self._running = False; return
            self._vol_added = i * 1.0
            ph = _strong_acid_base_ph(m_acid, v_acid, m_base, self._vol_added)
            self._titration_data.append((self._vol_added, ph))
            self._update_display(ph, v_eq, m_acid, v_acid, m_base, acid, base, indicator, a_val, b_val)
            self.after(60, lambda: step(i + 1))
        step(1)

    def _update_display(self, ph, v_eq, m_acid, v_acid, m_base, acid, base, indicator, a_val, b_val):
        ind_info = INDICATORS[indicator]
        lo, hi = ind_info["range"]
        ind_col = ind_info["base_color"] if ph >= hi else ind_info["acid_color"]

        # Smooth color transition for flask
        flask_col = ("#8B0000" if ph < 4 else "#CC5500" if ph < 6
                     else "#006600" if ph < 7.5 else "#0055AA" if ph < 9 else "#4B0082")
        self._current_flask_color = flask_col
        self._flask_anim.set_color(flask_col)

        self._draw_apparatus_overlay()
        self._vol_lbl.configure(text=f"{self._vol_added:.2f} mL")
        self._ph_lbl.configure(text=f"{ph:.2f}")
        self._ind_dot.configure(text_color=ind_col)

        at_eq = abs(self._vol_added - v_eq) < 0.6
        self._status_lbl.configure(
            text="ENDPOINT!" if at_eq else ("Excess" if self._vol_added > v_eq else "Titrating..."),
            text_color=ACCENT_GREEN if at_eq else TEXT_PRIMARY)

        obs = (f"Vol added: {self._vol_added:.2f} mL | pH = {ph:.2f}\n"
               f"Indicator ({indicator}): "
               f"{'Transitioning' if lo <= ph <= hi else ('Basic' if ph > hi else 'Acidic')} colour\n")
        if at_eq:
            obs += f"EQUIVALENCE POINT reached at ~{v_eq:.2f} mL base!\n"
        self._obs_text.configure(state="normal")
        self._obs_text.delete("1.0", "end")
        self._obs_text.insert("end", obs)
        self._obs_text.configure(state="disabled")

        conc_u = calculate_unknown_concentration(m_base, self._vol_added, v_acid, b_val, a_val)
        result = (f"{'─'*38}\n"
                  f"  Acid : {acid}\n  Base : {base}\n  Indicator: {indicator}\n"
                  f"{'─'*38}\n"
                  f"  V(acid)        = {v_acid:.2f} mL\n"
                  f"  M(acid)        = {m_acid:.4f} mol/L\n"
                  f"  V(base) added  = {self._vol_added:.2f} mL\n"
                  f"  M(base)        = {m_base:.4f} mol/L\n"
                  f"{'─'*38}\n"
                  f"  Equivalence V  = {v_eq:.3f} mL\n"
                  f"  Current pH     = {ph:.4f}\n"
                  f"  Calc. [Acid]   = {conc_u:.4f} mol/L\n"
                  f"  (via M\u2081V\u2081 = M\u2082V\u2082)\n{'─'*38}\n")
        self._result_text.configure(state="normal")
        self._result_text.delete("1.0", "end")
        self._result_text.insert("end", result)
        self._result_text.configure(state="disabled")

        if len(self._titration_data) >= 2:
            vols = [p[0] for p in self._titration_data]
            phs  = [p[1] for p in self._titration_data]
            self._ax.cla()
            self._ax.set_facecolor(BG_CARD)
            for sp in self._ax.spines.values(): sp.set_edgecolor(BORDER)
            self._ax.tick_params(colors=TEXT_SECONDARY, labelsize=8)
            self._ax.set_xlabel("Volume of Base Added (mL)", color=TEXT_SECONDARY, fontsize=8)
            self._ax.set_ylabel("pH", color=TEXT_SECONDARY, fontsize=8)
            self._ax.set_title("Titration Curve", color=ACCENT, fontsize=9)
            self._ax.set_ylim(0, 14)
            self._ax.plot(vols, phs, color=ACCENT, linewidth=2)
            self._ax.axhline(7, color=ACCENT_YELLOW, linestyle='--', linewidth=0.8, alpha=0.5)
            self._ax.axvline(v_eq, color=ACCENT_GREEN, linestyle=':', linewidth=1, alpha=0.7)
            self._ax.scatter([self._vol_added], [ph], color=ACCENT_RED, s=30, zorder=5)
            self._fig.tight_layout(pad=0.5)
            self._mpl_canvas.draw()

        log_experiment("Titration", f"{acid} + {base}",
                       {"v_acid": v_acid, "m_acid": m_acid, "m_base": m_base,
                        "vol_added": self._vol_added},
                       f"pH={ph:.2f}, V_eq={v_eq:.2f} mL")

    def _show_full_curve(self):
        params = self._get_params()
        if not params: return
        v_acid, m_acid, m_base, acid, base, a_val, b_val, _, indicator = params
        try:
            points, v_eq = titration_curve_points(m_acid, v_acid, m_base)
        except ValueError as e:
            messagebox.showerror("Error", str(e)); return

        win = ctk.CTkToplevel(self)
        win.title("Full Titration Curve")
        win.geometry("700x520")
        win.configure(fg_color=BG_DARK)

        fig, ax = plt.subplots(figsize=(6.5, 4.5))
        fig.patch.set_facecolor(BG_DARK)
        ax.set_facecolor(BG_CARD)
        for sp in ax.spines.values(): sp.set_edgecolor(BORDER)
        ax.tick_params(colors=TEXT_SECONDARY)
        vols = [p[0] for p in points]; phs = [p[1] for p in points]
        ax.plot(vols, phs, color=ACCENT, linewidth=2.5, label="pH curve")
        ax.axhline(7, color=ACCENT_YELLOW, linestyle='--', linewidth=1, alpha=0.8, label="pH 7")
        ax.axvline(v_eq, color=ACCENT_GREEN, linestyle='--', linewidth=1.5, alpha=0.9,
                   label=f"Equivalence ({v_eq:.2f} mL)")
        ind_info = INDICATORS[indicator]
        ax.axhspan(*ind_info["range"], alpha=0.15, color=ACCENT2, label=f"{indicator} range")
        ax.set_xlabel("Volume of Base Added (mL)", color=TEXT_SECONDARY)
        ax.set_ylabel("pH", color=TEXT_SECONDARY)
        ax.set_title(f"Titration Curve: {acid} vs {base}", color=ACCENT, fontsize=11)
        ax.set_ylim(0, 14)
        ax.legend(fontsize=8, facecolor=BG_CARD, labelcolor=TEXT_PRIMARY)
        fig.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=win)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=12, pady=8)
        ctk.CTkLabel(win, text=f"Equivalence point: {v_eq:.3f} mL | Model: strong acid-strong base",
                     font=FONT_SMALL, text_color=ACCENT_YELLOW).pack(pady=(0, 8))

    def _reset_state(self):
        self._vol_added = 0.0; self._running = False; self._titration_data = []

    def _reset(self):
        self._reset_state()
        self._current_flask_color = "#1A3A6C"
        self._flask_anim.set_color(self._current_flask_color)
        self._draw_apparatus_overlay()
        self._vol_lbl.configure(text="0.00 mL")
        self._ph_lbl.configure(text="-")
        self._ind_dot.configure(text_color="#FFFFFF")
        self._status_lbl.configure(text="Ready", text_color=TEXT_PRIMARY)
        for tb, msg in [(self._obs_text, "Experiment reset.\n"),
                        (self._result_text, "Results will appear here after adding titrant.\n")]:
            tb.configure(state="normal"); tb.delete("1.0", "end"); tb.insert("end", msg)
            tb.configure(state="disabled")
        self._ax.cla()
        self._ax.set_facecolor(BG_CARD); self._ax.set_ylim(0, 14)
        self._ax.axhline(7, color=ACCENT_YELLOW, linestyle='--', linewidth=0.8, alpha=0.5)
        self._ax.set_title("Titration Curve", color=ACCENT, fontsize=9)
        self._ax.set_xlabel("Volume of Base Added (mL)", color=TEXT_SECONDARY, fontsize=8)
        self._ax.set_ylabel("pH", color=TEXT_SECONDARY, fontsize=8)
        self._mpl_canvas.draw()
