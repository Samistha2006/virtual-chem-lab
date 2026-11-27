"""
ChemLab – Settings Module
"""
import customtkinter as ctk
import json, os

from utils.theme import *

SETTINGS_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'settings.json')
DEFAULT_SETTINGS = {"theme": "Dark", "font_size": "Medium",
                    "student_name": "", "institution": "", "decimal_places": 4}

_BF = (FONT_FAMILY, 11, "bold")


def load_settings():
    if os.path.exists(SETTINGS_PATH):
        try:
            with open(SETTINGS_PATH, 'r', encoding='utf-8') as f:
                return {**DEFAULT_SETTINGS, **json.load(f)}
        except Exception:
            pass
    return DEFAULT_SETTINGS.copy()


def save_settings(data: dict):
    os.makedirs(os.path.dirname(SETTINGS_PATH), exist_ok=True)
    with open(SETTINGS_PATH, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)


class SettingsPage(ctk.CTkFrame):
    def __init__(self, parent, navigate_callback):
        super().__init__(parent, fg_color=BG_DARK)
        self.navigate = navigate_callback
        self._settings = load_settings()
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color=CU_NAVY, corner_radius=0, height=50)
        hdr.pack(fill="x"); hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text="⚙️  Settings",
                     font=FONT_H2, text_color=CU_GOLD_LIGHT).pack(side="left", padx=20, pady=8)

        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=12, pady=10)

        def _section(title):
            ctk.CTkLabel(scroll, text=title, font=FONT_H3, text_color=CU_GOLD_DARK).pack(
                anchor="w", padx=16, pady=(14, 4))
            ctk.CTkFrame(scroll, fg_color=BORDER, height=1).pack(fill="x", padx=16, pady=(0, 4))

        # Appearance
        _section("🎨  Appearance")
        ctk.CTkLabel(scroll, text="Theme:", font=FONT_BODY,
                     text_color=CU_NAVY).pack(anchor="w", padx=24, pady=2)
        self._theme_var = ctk.StringVar(value=self._settings.get("theme", "Dark"))
        ctk.CTkSegmentedButton(scroll, values=["Dark", "Light", "System"],
                               variable=self._theme_var,
                               fg_color=BG_CARD2, selected_color=ACCENT,
                               selected_hover_color=ACCENT2,
                               unselected_color=BG_CARD2, text_color=TEXT_PRIMARY,
                               font=FONT_BODY, width=300).pack(anchor="w", padx=24, pady=4)

        ctk.CTkLabel(scroll, text="Font Size:", font=FONT_BODY,
                     text_color=CU_NAVY).pack(anchor="w", padx=24, pady=2)
        self._font_var = ctk.StringVar(value=self._settings.get("font_size", "Medium"))
        ctk.CTkSegmentedButton(scroll, values=["Small", "Medium", "Large"],
                               variable=self._font_var,
                               fg_color=BG_CARD2, selected_color=ACCENT,
                               selected_hover_color=ACCENT2,
                               unselected_color=BG_CARD2, text_color=TEXT_PRIMARY,
                               font=FONT_BODY, width=300).pack(anchor="w", padx=24, pady=4)

        # Student info
        _section("👤  Student Information")
        ctk.CTkLabel(scroll, text="Student Name (used in reports):", font=FONT_BODY,
                     text_color=CU_NAVY).pack(anchor="w", padx=24, pady=2)
        self._name_entry = ctk.CTkEntry(scroll, placeholder_text="Your full name",
                                        **ENTRY_STYLE, width=360, height=32, font=FONT_BODY)
        self._name_entry.pack(anchor="w", padx=24, pady=4)
        self._name_entry.insert(0, self._settings.get("student_name", ""))

        ctk.CTkLabel(scroll, text="Institution / College:", font=FONT_BODY,
                     text_color=CU_NAVY).pack(anchor="w", padx=24, pady=2)
        self._inst_entry = ctk.CTkEntry(scroll, placeholder_text="Your college name",
                                        **ENTRY_STYLE, width=360, height=32, font=FONT_BODY)
        self._inst_entry.pack(anchor="w", padx=24, pady=4)
        self._inst_entry.insert(0, self._settings.get("institution", ""))

        # Calculations
        _section("🔢  Calculation Settings")
        ctk.CTkLabel(scroll, text="Decimal Places:", font=FONT_BODY,
                     text_color=CU_NAVY).pack(anchor="w", padx=24, pady=2)
        self._dp_var = ctk.StringVar(value=str(self._settings.get("decimal_places", 4)))
        ctk.CTkSegmentedButton(scroll, values=["2", "3", "4", "6"],
                               variable=self._dp_var,
                               fg_color=BG_CARD2, selected_color=ACCENT,
                               selected_hover_color=ACCENT2,
                               unselected_color=BG_CARD2, text_color=TEXT_PRIMARY,
                               font=FONT_BODY, width=280).pack(anchor="w", padx=24, pady=4)

        # About
        _section("ℹ️  About ChemLab")
        about = ctk.CTkFrame(scroll, fg_color=BG_CARD, corner_radius=CORNER,
                             border_color=BORDER, border_width=1)
        about.pack(fill="x", padx=24, pady=4)
        ctk.CTkLabel(about,
                     text="ChemLab – Virtual Chemistry Laboratory  |  Version 1.0  |  Python Edition\n\n"
                          "Built with: Python, CustomTkinter, Matplotlib, NumPy, ReportLab\n\n"
                          "Modules: Titration Lab, pH Simulator, Reaction Simulator,\n"
                          "Molar Mass Calculator, Equation Balancer, Graph Generator,\n"
                          "Laboratory Notebook, Chemistry Quiz, PDF Report Generator\n\n"
                          "All simulated values are educational approximations only.",
                     font=FONT_BODY, text_color=TEXT_SECONDARY,
                     justify="left").pack(padx=16, pady=12)

        ctk.CTkButton(scroll, text="💾  Save Settings",
                      command=self._save,
                      **BTN_PRIMARY, font=_BF, height=36, width=200).pack(
                          anchor="w", padx=24, pady=16)

    def _save(self):
        self._settings.update({
            "theme":          self._theme_var.get(),
            "font_size":      self._font_var.get(),
            "student_name":   self._name_entry.get().strip(),
            "institution":    self._inst_entry.get().strip(),
            "decimal_places": int(self._dp_var.get()),
        })
        save_settings(self._settings)
        theme_map = {"Dark": "dark", "Light": "light", "System": "system"}
        ctk.set_appearance_mode(theme_map.get(self._settings["theme"], "dark"))
        from tkinter import messagebox
        messagebox.showinfo("Settings", "Settings saved.")
