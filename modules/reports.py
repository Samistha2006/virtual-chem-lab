"""
ChemLab – PDF Report Generator
"""
import customtkinter as ctk
from tkinter import messagebox, filedialog
import datetime, os

from utils.theme import *
from utils.storage import get_all_notebook_entries

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                     Table, TableStyle, HRFlowable)
    from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
    REPORTLAB_OK = True
except ImportError:
    REPORTLAB_OK = False

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'reports_output')

TEMPLATES = [
    "Acid-Base Titration Lab",
    "pH Determination Experiment",
    "Chemical Reaction Study",
    "Molar Mass Determination",
    "Chemical Equation Balancing",
    "Custom Experiment",
]

_BF = (FONT_FAMILY, 11, "bold")
_NF = (FONT_FAMILY, 11)

TEMPLATE_DATA = {
    "Acid-Base Titration Lab": {
        "objective": "To determine the concentration of an acid by titrating against a standard base using an appropriate indicator.",
        "theory": "Acid-base titration uses M1V1 = M2V2 where M is molarity and V is volume. The equivalence point is where moles of acid equal moles of base. An indicator signals the endpoint visually.",
        "obs": "1. Acid placed in conical flask.\n2. Standard NaOH added from burette.\n3. Phenolphthalein changed from colourless to pink at endpoint.\n4. Volume of NaOH used = ___ mL",
        "calc": "M1V1 = M2V2\nM(acid) x V(acid) = M(base) x V(base)\nM(acid) = M(base) x V(base) / V(acid)",
        "results": "Concentration of acid = ___ mol/L\nEquivalence volume = ___ mL",
        "conclusion": "The acid concentration was determined using acid-base titration, demonstrating the principle of neutralisation."
    },
    "pH Determination Experiment": {
        "objective": "To measure and compare the pH of various solutions and classify them.",
        "theory": "pH = -log10[H+]. At 25 C: pH < 7 is acidic, pH = 7 is neutral, pH > 7 is basic.",
        "obs": "Lemon juice: pH ~ 2.3 (acidic)\nPure water: pH = 7.0 (neutral)\nSoap solution: pH ~ 9.5 (basic)",
        "calc": "[H+] = 10^(-pH)\npH 3: [H+] = 1 x 10^-3 mol/L",
        "results": "pH < 7 is acidic; pH = 7 is neutral; pH > 7 is basic.",
        "conclusion": "The pH simulator confirmed the logarithmic relationship between H+ concentration and pH."
    },
}


class ReportsPage(ctk.CTkFrame):
    def __init__(self, parent, navigate_callback):
        super().__init__(parent, fg_color=BG_DARK)
        self.navigate = navigate_callback
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color=CU_NAVY, corner_radius=0, height=50)
        hdr.pack(fill="x"); hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text="📄  PDF Report Generator",
                     font=FONT_H2, text_color=CU_GOLD_LIGHT).pack(side="left", padx=20, pady=8)
        ctk.CTkLabel(hdr, text="Academic-quality PDF reports",
                     font=FONT_SMALL, text_color=CU_WHITE).pack(side="right", padx=20)

        if not REPORTLAB_OK:
            ctk.CTkLabel(self,
                         text="ReportLab not found.\nRun: pip install reportlab",
                         font=FONT_H2, text_color=ACCENT_RED).pack(expand=True)
            return

        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=12, pady=10)
        content.columnconfigure(0, weight=0, minsize=320)
        content.columnconfigure(1, weight=1)
        content.rowconfigure(0, weight=1)

        left = ctk.CTkScrollableFrame(content, fg_color=BG_CARD, corner_radius=CORNER,
                                      border_color=BORDER, border_width=1, width=300)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self._build_form(left)

        self._right = ctk.CTkScrollableFrame(content, fg_color=BG_CARD, corner_radius=CORNER,
                                             border_color=BORDER, border_width=1)
        self._right.grid(row=0, column=1, sticky="nsew")
        self._show_welcome()

    def _build_form(self, parent):
        p = {"padx": 12}

        ctk.CTkLabel(parent, text="Report Details", font=FONT_H3,
                     text_color=ACCENT).pack(anchor="w", padx=12, pady=(14, 2))
        ctk.CTkFrame(parent, fg_color=BORDER, height=1).pack(fill="x", padx=12)

        fields_top = [
            ("_f_name",  "Student Name:", "Your full name"),
            ("_f_title", "Experiment Title:", "Experiment title"),
            ("_f_date",  "Date:", "DD/MM/YYYY"),
        ]
        for attr, lbl, ph in fields_top:
            ctk.CTkLabel(parent, text=lbl, font=FONT_BODY,
                         text_color=TEXT_SECONDARY).pack(anchor="w", **p)
            entry = ctk.CTkEntry(parent, placeholder_text=ph,
                                 **ENTRY_STYLE, width=280, height=32, font=FONT_BODY)
            entry.pack(**p)
            setattr(self, attr, entry)
        self._f_date.insert(0, datetime.date.today().strftime("%d/%m/%Y"))

        ctk.CTkLabel(parent, text="Template:", font=FONT_BODY,
                     text_color=TEXT_SECONDARY).pack(anchor="w", **p)
        self._f_template = ctk.StringVar(value=TEMPLATES[0])
        ctk.CTkComboBox(parent, values=TEMPLATES, variable=self._f_template,
                        fg_color=BG_INPUT, button_color=ACCENT, border_color=BORDER,
                        dropdown_fg_color=CU_WHITE, text_color=TEXT_INPUT,
                        font=FONT_BODY, width=280,
                        command=self._on_template_change).pack(**p)

        textbox_fields = [
            ("_f_objective",  "Objective:", 60),
            ("_f_theory",     "Theory:", 70),
            ("_f_obs",        "Observations:", 70),
            ("_f_calc",       "Calculations:", 70),
            ("_f_results",    "Results:", 50),
            ("_f_conclusion", "Conclusion:", 60),
        ]
        for attr, lbl, h in textbox_fields:
            ctk.CTkLabel(parent, text=lbl, font=FONT_BODY,
                         text_color=TEXT_SECONDARY).pack(anchor="w", **p)
            tb = ctk.CTkTextbox(parent, height=h, font=FONT_BODY,
                                fg_color=BG_INPUT, text_color=TEXT_INPUT,
                                border_color=BORDER, border_width=1, corner_radius=6)
            tb.pack(fill="x", **p)
            setattr(self, attr, tb)

        ctk.CTkFrame(parent, fg_color=BORDER, height=1).pack(fill="x", padx=12, pady=4)
        ctk.CTkLabel(parent, text="Load from Notebook:", font=FONT_BODY,
                     text_color=TEXT_SECONDARY).pack(anchor="w", **p)
        entries = get_all_notebook_entries()
        nb_names = ["-- None --"] + [f"#{e['id']}: {e['title'][:28]}" for e in entries]
        self._nb_map = {f"#{e['id']}: {e['title'][:28]}": e for e in entries}
        self._f_notebook = ctk.StringVar(value="-- None --")
        ctk.CTkComboBox(parent, values=nb_names, variable=self._f_notebook,
                        fg_color=BG_INPUT, button_color=ACCENT, border_color=BORDER,
                        dropdown_fg_color=CU_WHITE, text_color=TEXT_INPUT,
                        font=FONT_BODY, width=280,
                        command=self._load_from_notebook).pack(**p)

        ctk.CTkFrame(parent, fg_color=BORDER, height=1).pack(fill="x", padx=12, pady=4)
        ctk.CTkButton(parent, text="📋  Preview Report",
                      command=self._preview,
                      **BTN_SECONDARY, font=_NF, height=36, width=280).pack(padx=12, pady=4)
        ctk.CTkButton(parent, text="⬇  Generate & Save PDF",
                      command=self._generate_pdf,
                      **BTN_PRIMARY, font=_BF, height=36, width=280).pack(padx=12, pady=(4, 14))

        self._on_template_change(TEMPLATES[0])

    def _on_template_change(self, value):
        data = TEMPLATE_DATA.get(value, {})
        self._f_title.delete(0, "end"); self._f_title.insert(0, value)
        for attr, key in [("_f_objective","objective"),("_f_theory","theory"),
                          ("_f_obs","obs"),("_f_calc","calc"),
                          ("_f_results","results"),("_f_conclusion","conclusion")]:
            tb = getattr(self, attr, None)
            if tb:
                tb.delete("1.0", "end")
                tb.insert("end", data.get(key, ""))

    def _load_from_notebook(self, value):
        if value == "-- None --": return
        entry = self._nb_map.get(value)
        if not entry: return
        self._f_title.delete(0, "end"); self._f_title.insert(0, entry.get("title", ""))
        self._f_date.delete(0, "end");  self._f_date.insert(0, entry.get("date", ""))
        for attr, key in [("_f_objective","objective"),("_f_theory","procedure"),
                          ("_f_obs","observations"),("_f_calc","calculations"),
                          ("_f_conclusion","conclusion")]:
            tb = getattr(self, attr)
            tb.delete("1.0", "end"); tb.insert("end", entry.get(key, ""))

    def _get_data(self):
        return {
            "student_name": self._f_name.get().strip() or "Student",
            "title":        self._f_title.get().strip() or "Experiment Report",
            "date":         self._f_date.get().strip() or datetime.date.today().strftime("%d/%m/%Y"),
            "objective":    self._f_objective.get("1.0", "end").strip(),
            "theory":       self._f_theory.get("1.0", "end").strip(),
            "observations": self._f_obs.get("1.0", "end").strip(),
            "calculations": self._f_calc.get("1.0", "end").strip(),
            "results":      self._f_results.get("1.0", "end").strip(),
            "conclusion":   self._f_conclusion.get("1.0", "end").strip(),
        }

    def _show_welcome(self):
        for w in self._right.winfo_children(): w.destroy()
        ctk.CTkLabel(self._right,
                     text="Fill in the details and click\n'Preview' or 'Generate & Save PDF'.",
                     font=FONT_BODY, text_color=TEXT_SECONDARY).pack(pady=60)

    def _preview(self):
        data = self._get_data()
        for w in self._right.winfo_children(): w.destroy()
        p = self._right

        hc = ctk.CTkFrame(p, fg_color=BG_CARD2, corner_radius=10,
                          border_color=ACCENT, border_width=2)
        hc.pack(fill="x", padx=16, pady=(14, 6))
        ctk.CTkLabel(hc, text="ChemLab – Virtual Chemistry Laboratory",
                     font=(FONT_FAMILY, 11, "bold"), text_color=ACCENT).pack(pady=(10, 2))
        ctk.CTkLabel(hc, text=data["title"],
                     font=(FONT_FAMILY, 15, "bold"), text_color=TEXT_PRIMARY).pack()
        ctk.CTkLabel(hc, text=f"Student: {data['student_name']}  |  Date: {data['date']}",
                     font=FONT_SMALL, text_color=TEXT_SECONDARY).pack(pady=(2, 10))

        for heading, content in [
            ("Objective", data["objective"]), ("Theory", data["theory"]),
            ("Observations", data["observations"]), ("Calculations", data["calculations"]),
            ("Results", data["results"]), ("Conclusion", data["conclusion"]),
        ]:
            if not content: continue
            ctk.CTkLabel(p, text=heading, font=(FONT_FAMILY, 11, "bold"),
                         text_color=ACCENT).pack(anchor="w", padx=16, pady=(8, 2))
            box = ctk.CTkTextbox(p, height=65, font=FONT_BODY,
                                 fg_color=BG_INPUT, text_color=TEXT_INPUT,
                                 border_color=BORDER, border_width=1, corner_radius=6)
            box.pack(fill="x", padx=16, pady=(0, 4))
            box.insert("end", content)
            box.configure(state="disabled")

    def _generate_pdf(self):
        data = self._get_data()
        default_name = f"ChemLab_{data['title'][:20].replace(' ', '_')}.pdf"
        path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
            initialfile=default_name, initialdir=OUTPUT_DIR,
            title="Save PDF Report")
        if not path: return
        try:
            self._build_pdf(data, path)
            messagebox.showinfo("Success", f"PDF saved to:\n{path}")
        except Exception as e:
            messagebox.showerror("PDF Error", f"Could not generate PDF:\n{e}")

    def _build_pdf(self, data: dict, path: str):
        doc = SimpleDocTemplate(path, pagesize=A4,
                                leftMargin=2.5*cm, rightMargin=2.5*cm,
                                topMargin=2.5*cm, bottomMargin=2.5*cm)
        styles = getSampleStyleSheet()
        def _s(name, parent='Normal', **kw):
            return ParagraphStyle(name, parent=styles[parent], **kw)

        s_title    = _s('t', 'Title',   fontSize=20, textColor=colors.HexColor('#003399'),
                        spaceAfter=4,  alignment=TA_CENTER)
        s_sub      = _s('s', 'Normal',  fontSize=13, textColor=colors.HexColor('#005FA3'),
                        spaceAfter=2,  alignment=TA_CENTER)
        s_heading  = _s('h', 'Heading2',fontSize=12, textColor=colors.HexColor('#003399'),
                        spaceBefore=10,spaceAfter=4)
        s_body     = _s('b', 'Normal',  fontSize=10, leading=14, spaceAfter=4,
                        alignment=TA_JUSTIFY)
        s_small    = _s('sm','Normal',  fontSize=8,  textColor=colors.grey,
                        alignment=TA_CENTER)

        story = []
        story.append(Paragraph("ChemLab – Virtual Chemistry Laboratory", s_sub))
        story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#003399')))
        story.append(Spacer(1, 0.3*cm))
        story.append(Paragraph("Experiment Report", s_title))
        story.append(Paragraph(data['title'], s_sub))
        story.append(Spacer(1, 0.2*cm))

        meta = Table([["Student:", data['student_name'], "Date:", data['date']]],
                     colWidths=[3*cm, 7*cm, 2*cm, 4*cm])
        meta.setStyle(TableStyle([
            ('FONTNAME',    (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE',    (0, 0), (-1, -1), 10),
            ('FONTNAME',    (0, 0), (0,  -1), 'Helvetica-Bold'),
            ('FONTNAME',    (2, 0), (2,  -1), 'Helvetica-Bold'),
            ('TEXTCOLOR',   (0, 0), (0,  -1), colors.HexColor('#003399')),
            ('TEXTCOLOR',   (2, 0), (2,  -1), colors.HexColor('#003399')),
            ('BOTTOMPADDING',(0,0), (-1, -1), 6),
        ]))
        story.append(meta)
        story.append(HRFlowable(width="100%", thickness=1, color=colors.lightblue))
        story.append(Spacer(1, 0.3*cm))

        for heading, content in [
            ("1. Objective",    data['objective']),
            ("2. Theory",       data['theory']),
            ("3. Procedure",    "Performed using ChemLab Virtual Chemistry Laboratory.\n"
                                "All results are simulated values for educational purposes."),
            ("4. Observations", data['observations']),
            ("5. Calculations", data['calculations']),
            ("6. Results",      data['results']),
            ("7. Conclusion",   data['conclusion']),
        ]:
            if not content.strip(): continue
            story.append(Paragraph(heading, s_heading))
            for line in content.split('\n'):
                if line.strip():
                    story.append(Paragraph(line.strip(), s_body))
            story.append(Spacer(1, 0.2*cm))

        story.append(HRFlowable(width="100%", thickness=1, color=colors.lightblue))
        story.append(Spacer(1, 0.3*cm))
        story.append(Paragraph(
            "Disclaimer: This report was generated using ChemLab simulation software. "
            "Values are educational approximations, not actual laboratory measurements.", s_small))
        story.append(Paragraph(
            f"Generated by ChemLab v1.0 | {datetime.datetime.now().strftime('%d %B %Y, %H:%M')}",
            s_small))
        doc.build(story)
