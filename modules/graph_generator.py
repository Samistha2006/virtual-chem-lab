"""
ChemLab – Scientific Graph Generator
"""
import customtkinter as ctk
from tkinter import messagebox, filedialog
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

from utils.theme import *
from utils.storage import log_experiment

SAMPLE_DATASETS = {
    "Titration Curve (HCl vs NaOH)": {
        "x_label": "Volume of NaOH Added (mL)", "y_label": "pH",
        "x": [0,5,10,15,20,22,23,24,24.5,25,25.5,26,27,28,30,35,40],
        "y": [1.0,1.3,1.5,1.8,2.1,2.4,2.7,3.5,5.0,7.0,9.0,10.5,11.3,11.6,11.9,12.2,12.4],
        "type": "line"},
    "pH vs Concentration": {
        "x_label": "Concentration (mol/L)", "y_label": "pH",
        "x": [0.001,0.005,0.01,0.05,0.1,0.5,1.0],
        "y": [3.0,2.3,2.0,1.3,1.0,0.3,0.0], "type": "line"},
    "Volume vs Temperature (Gas Law)": {
        "x_label": "Temperature (K)", "y_label": "Volume (L)",
        "x": [200,250,300,350,400,450,500],
        "y": [1.63,2.04,2.45,2.86,3.27,3.68,4.08], "type": "scatter"},
    "Pressure vs Volume (Boyle's Law)": {
        "x_label": "Volume (L)", "y_label": "Pressure (atm)",
        "x": [1.0,1.5,2.0,2.5,3.0,3.5,4.0],
        "y": [4.0,2.67,2.0,1.60,1.33,1.14,1.0], "type": "scatter"},
    "Reaction Rate vs Temperature": {
        "x_label": "Temperature (C)", "y_label": "Relative Rate",
        "x": [0,10,20,30,40,50,60],
        "y": [0.25,0.5,1.0,2.0,4.0,8.0,16.0], "type": "line"},
}

GRAPH_TYPES = ["Line Graph","Scatter Plot","Bar Chart","Area Chart"]
PALETTES = {
    "Cyan (default)": ACCENT,
    "Green":          ACCENT_GREEN,
    "Yellow":         ACCENT_YELLOW,
    "Red":            ACCENT_RED,
    "Purple":         ACCENT_PURPLE,
    "Teal":           ACCENT2,
}

_BF = (FONT_FAMILY, 11, "bold")
_NF = (FONT_FAMILY, 11)


class GraphGeneratorPage(ctk.CTkFrame):
    def __init__(self, parent, navigate_callback):
        super().__init__(parent, fg_color=BG_DARK)
        self.navigate = navigate_callback
        self._fig = self._ax = self._mpl_canvas = None
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color=CU_NAVY, corner_radius=0, height=50)
        hdr.pack(fill="x"); hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text="📈  Scientific Graph Generator",
                     font=FONT_H2, text_color=CU_GOLD_LIGHT).pack(side="left", padx=20, pady=8)
        ctk.CTkLabel(hdr, text="Plot and export experiment data",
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

        right = ctk.CTkFrame(content, fg_color=BG_CARD, corner_radius=CORNER,
                             border_color=BORDER, border_width=1)
        right.grid(row=0, column=1, sticky="nsew")
        right.rowconfigure(1, weight=1); right.columnconfigure(0, weight=1)
        self._build_graph_area(right)

    def _build_controls(self, parent):
        p = {"padx": 12}

        ctk.CTkLabel(parent, text="Data Input", font=FONT_H3,
                     text_color=ACCENT).pack(anchor="w", padx=12, pady=(14, 2))
        ctk.CTkFrame(parent, fg_color=BORDER, height=1).pack(fill="x", padx=12)

        for attr, lbl, placeholder in [
            ("_x_entry", "X Values (comma-separated):", "e.g. 0, 5, 10, 15, 20"),
            ("_y_entry", "Y Values (comma-separated):", "e.g. 1.0, 1.5, 7.0, 12.0"),
            ("_title_entry", "Chart Title:", "e.g. Titration Curve"),
            ("_xlabel_entry", "X-axis Label:", "e.g. Volume (mL)"),
            ("_ylabel_entry", "Y-axis Label:", "e.g. pH"),
        ]:
            ctk.CTkLabel(parent, text=lbl, font=FONT_BODY,
                         text_color=TEXT_SECONDARY).pack(anchor="w", **p)
            entry = ctk.CTkEntry(parent, placeholder_text=placeholder,
                                 **ENTRY_STYLE, width=280, height=32, font=FONT_BODY)
            entry.pack(**p)
            setattr(self, attr, entry)
        self._title_entry.insert(0, "Experiment Data")
        self._xlabel_entry.insert(0, "X axis")
        self._ylabel_entry.insert(0, "Y axis")

        ctk.CTkFrame(parent, fg_color=BORDER, height=1).pack(fill="x", padx=12, pady=4)
        ctk.CTkLabel(parent, text="Chart Settings", font=FONT_H3,
                     text_color=ACCENT).pack(anchor="w", **p)

        ctk.CTkLabel(parent, text="Graph Type:", font=FONT_BODY,
                     text_color=TEXT_SECONDARY).pack(anchor="w", **p)
        self._graph_type = ctk.StringVar(value="Line Graph")
        ctk.CTkComboBox(parent, values=GRAPH_TYPES, variable=self._graph_type,
                        fg_color=BG_INPUT, button_color=ACCENT, border_color=BORDER,
                        dropdown_fg_color=CU_WHITE, text_color=TEXT_INPUT,
                        font=FONT_BODY, width=280).pack(**p)

        ctk.CTkLabel(parent, text="Colour:", font=FONT_BODY,
                     text_color=TEXT_SECONDARY).pack(anchor="w", **p)
        self._palette = ctk.StringVar(value="Cyan (default)")
        ctk.CTkComboBox(parent, values=list(PALETTES.keys()), variable=self._palette,
                        fg_color=BG_INPUT, button_color=ACCENT, border_color=BORDER,
                        dropdown_fg_color=CU_WHITE, text_color=TEXT_INPUT,
                        font=FONT_BODY, width=280).pack(**p)

        self._show_points = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(parent, text="Show Data Points", variable=self._show_points,
                        font=FONT_BODY, text_color=TEXT_PRIMARY,
                        fg_color=ACCENT, hover_color=ACCENT2).pack(anchor="w", **p)
        self._show_grid = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(parent, text="Show Grid", variable=self._show_grid,
                        font=FONT_BODY, text_color=TEXT_PRIMARY,
                        fg_color=ACCENT, hover_color=ACCENT2).pack(anchor="w", **p)

        ctk.CTkFrame(parent, fg_color=BORDER, height=1).pack(fill="x", padx=12, pady=4)
        ctk.CTkButton(parent, text="📈  Generate Graph",
                      command=self._generate,
                      **BTN_PRIMARY, font=_BF, height=36, width=280).pack(padx=12, pady=4)
        ctk.CTkButton(parent, text="💾  Save as PNG",
                      command=self._save_png,
                      **BTN_SECONDARY, font=_NF, height=36, width=280).pack(padx=12, pady=2)

        ctk.CTkFrame(parent, fg_color=BORDER, height=1).pack(fill="x", padx=12, pady=4)
        ctk.CTkLabel(parent, text="Sample Datasets", font=FONT_H3,
                     text_color=ACCENT).pack(anchor="w", **p)
        for name in SAMPLE_DATASETS:
            ctk.CTkButton(parent, text=name, width=280, height=28,
                          fg_color=BG_CARD2, hover_color=BG_HOVER,
                          text_color=TEXT_SECONDARY, font=(FONT_FAMILY, 9),
                          border_color=BORDER, border_width=1, corner_radius=6,
                          command=lambda n=name: self._load_sample(n)).pack(**p)

    def _build_graph_area(self, parent):
        ctk.CTkLabel(parent, text="Graph Preview", font=FONT_H3,
                     text_color=ACCENT).grid(row=0, column=0, sticky="w", padx=16, pady=(10, 4))
        self._fig, self._ax = plt.subplots(figsize=(7, 5))
        self._fig.patch.set_facecolor(BG_DARK)
        self._ax.set_facecolor(BG_CARD)
        for sp in self._ax.spines.values(): sp.set_edgecolor(BORDER)
        self._ax.tick_params(colors=TEXT_SECONDARY)
        self._ax.set_title("Load a sample or enter values to generate a graph",
                           color=TEXT_SECONDARY, fontsize=10)
        self._fig.tight_layout()
        self._mpl_canvas = FigureCanvasTkAgg(self._fig, master=parent)
        self._mpl_canvas.draw()
        self._mpl_canvas.get_tk_widget().grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

    # ── actions ───────────────────────────────────────────────────────────────
    def _load_sample(self, name):
        ds = SAMPLE_DATASETS[name]
        self._x_entry.delete(0, "end"); self._x_entry.insert(0, ", ".join(str(v) for v in ds["x"]))
        self._y_entry.delete(0, "end"); self._y_entry.insert(0, ", ".join(str(v) for v in ds["y"]))
        self._title_entry.delete(0, "end"); self._title_entry.insert(0, name)
        self._xlabel_entry.delete(0, "end"); self._xlabel_entry.insert(0, ds["x_label"])
        self._ylabel_entry.delete(0, "end"); self._ylabel_entry.insert(0, ds["y_label"])
        self._graph_type.set("Line Graph" if ds["type"] == "line" else "Scatter Plot")
        self._generate()

    def _parse_vals(self, raw, name):
        try:
            vals = [float(v.strip()) for v in raw.split(",") if v.strip()]
        except ValueError:
            raise ValueError(f"{name} contains non-numeric values.")
        if len(vals) < 2:
            raise ValueError(f"{name} needs at least 2 values.")
        return vals

    def _generate(self):
        try:
            x = self._parse_vals(self._x_entry.get(), "X values")
            y = self._parse_vals(self._y_entry.get(), "Y values")
        except ValueError as e:
            messagebox.showerror("Data Error", str(e)); return
        if len(x) != len(y):
            messagebox.showerror("Data Error",
                f"X and Y must have the same length ({len(x)} vs {len(y)})."); return

        color  = PALETTES.get(self._palette.get(), ACCENT)
        title  = self._title_entry.get() or "Experiment Data"
        xlabel = self._xlabel_entry.get() or "X"
        ylabel = self._ylabel_entry.get() or "Y"
        gtype  = self._graph_type.get()

        self._ax.cla()
        self._ax.set_facecolor(BG_CARD)
        for sp in self._ax.spines.values(): sp.set_edgecolor(BORDER)
        self._ax.tick_params(colors=TEXT_SECONDARY)

        if gtype == "Line Graph":
            self._ax.plot(x, y, color=color, linewidth=2.2, zorder=3)
            if self._show_points.get():
                self._ax.scatter(x, y, color=color, s=40, zorder=4,
                                 edgecolors="white", linewidths=0.5)
        elif gtype == "Scatter Plot":
            self._ax.scatter(x, y, color=color, s=60, zorder=3,
                             edgecolors="white", linewidths=0.5)
        elif gtype == "Bar Chart":
            self._ax.bar(x, y, color=color, alpha=0.8, edgecolor="white", linewidth=0.5)
        elif gtype == "Area Chart":
            self._ax.fill_between(x, y, alpha=0.4, color=color)
            self._ax.plot(x, y, color=color, linewidth=2.0)

        if self._show_grid.get():
            self._ax.grid(color=BORDER, linestyle='--', linewidth=0.5, alpha=0.6)

        self._ax.set_title(title, color=ACCENT, fontsize=11, pad=8)
        self._ax.set_xlabel(xlabel, color=TEXT_SECONDARY)
        self._ax.set_ylabel(ylabel, color=TEXT_SECONDARY)
        self._fig.tight_layout()
        self._mpl_canvas.draw()
        log_experiment("Graph Generator", title, {"points": len(x), "type": gtype},
                       f"Plotted {len(x)} data points")

    def _save_png(self):
        if self._fig is None:
            messagebox.showwarning("No Graph", "Generate a graph first."); return
        path = filedialog.asksaveasfilename(
            defaultextension=".png", filetypes=[("PNG Image", "*.png"), ("All files", "*.*")],
            initialfile="chemlab_graph.png", title="Save Graph")
        if path:
            self._fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=BG_DARK)
            messagebox.showinfo("Saved", f"Graph saved:\n{path}")
