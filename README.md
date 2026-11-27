# ChemLab – Virtual Chemistry Laboratory

A virtual chemistry laboratory for B.Sc. Chemistry first-semester students. ChemLab includes the original Python desktop application and a browser-based version that can be deployed as a static site.

---

## Features

| Module | Description |
|---|---|
| 🏠 Dashboard | Overview, stats, quick access, recent history |
| 🔬 Virtual Experiments | Landing page for all experiments |
| 🧪 Acid-Base Titration | Interactive burette, live titration curve, M₁V₁=M₂V₂ |
| 🌡️ pH Simulator | pH scale, indicator colours, H⁺ concentration |
| ⚗️ Reaction Simulator | 10 verified reactions with observations |
| ⚖️ Molar Mass Calculator | Formula parser with nested parentheses |
| ⚡ Equation Balancer | Linear algebra (SVD) balancing |
| 📈 Scientific Graphs | Plot and export experiment data |
| 📓 Laboratory Notebook | SQLite-backed experiment notes |
| ❓ Chemistry Quiz | 35 questions with instant feedback |
| 📄 PDF Reports | Professional academic PDF generation |
| ⚙️ Settings | Theme, student info, preferences |

---

## Installation

### 1. Prerequisites

- Python 3.10 or later (3.13 recommended)
- pip

### 2. Install dependencies

```
pip install -r requirements.txt
```

Or install individually:

```
pip install customtkinter matplotlib numpy pandas sympy reportlab Pillow
```

### 3. Run the application

```
python main.py
```

### 4. Run the browser version locally

From the project folder, start a local static web server:

```
python -m http.server 8000
```

Then open `http://localhost:8000` in a browser. Serve the files over HTTP rather than opening `index.html` directly, so the chemistry data files can load. Browser notebook entries, settings, and activity are saved in that browser's local storage.

### 5. Deploy the browser version to Vercel

The browser version is a static site (`index.html`, `styles.css`, and `app.js`) and does not require a Python server on Vercel.

1. Push the project to a GitHub repository.
2. Import that repository in Vercel.
3. Select **Other** as the framework preset; leave the build command and output directory empty.
4. Deploy from the project root.

Vercel will serve the browser app and the files in `data/`. The Python desktop app continues to run locally with `python main.py`.

---

## Project Structure

```
Virtual Chem Lab/
├── main.py                    # Application entry point
├── requirements.txt
├── README.md
├── modules/
│   ├── dashboard.py
│   ├── virtual_experiments.py
│   ├── titration.py
│   ├── ph_simulator.py
│   ├── reaction_simulator.py
│   ├── molar_mass.py
│   ├── equation_balancer.py
│   ├── graph_generator.py
│   ├── notebook.py
│   ├── quiz.py
│   ├── reports.py
│   └── settings.py
├── utils/
│   ├── chemistry_engine.py    # Core scientific calculations
│   ├── storage.py             # SQLite database operations
│   ├── validators.py          # Input validation
│   ├── calculations.py        # Calculation helpers
│   └── theme.py               # UI colour and style constants
├── data/
│   ├── elements.json          # 92-element periodic table data
│   ├── reactions.json         # 10 verified chemical reactions
│   └── quiz_questions.json    # 35 quiz questions
├── database/
│   └── chemlab.db             # SQLite database (auto-created)
└── reports_output/            # Generated PDF reports saved here
```

---

## Module Explanations (for Viva)

### 1. Acid-Base Titration Lab
Simulates adding a base from a burette into an acid in a conical flask. Uses **M₁V₁ = M₂V₂** to calculate the equivalence point. Plots a live pH curve. Supports 4 acids, 4 bases, and 5 indicators. The colour change is a simplified educational simulation, not a reproduction of actual laboratory chemistry.

### 2. pH Simulator
The pH scale runs from 0 (most acidic) to 14 (most basic). **pH = −log₁₀[H⁺]**. The simulator displays the universal indicator colour, hydrogen ion concentration, and classification for any input pH. Sample values are illustrative typical ranges.

### 3. Chemical Reaction Simulator
Contains 10 verified, correctly balanced example reactions across five types: combination, decomposition, displacement, double displacement, and neutralisation. Each reaction includes observations, explanation, and safety notes.

### 4. Molar Mass Calculator
Parses chemical formulas using recursive descent parsing. Supports nested parentheses (e.g. Ca(OH)₂, Al₂(SO₄)₃). Uses IUPAC 2021 standard atomic weights. Formula: **M = Σ(atomic mass × count)**.

### 5. Chemical Equation Balancer
Uses **Singular Value Decomposition (SVD)** to find the null-space of the atom-count matrix. Converts to the smallest positive integers. Verifies that atom counts match on both sides (conservation of mass). Works for any equation without ionic charges.

### 6. Scientific Graph Generator
Accepts comma-separated X and Y values, then plots line graphs, scatter plots, bar charts, or area charts using Matplotlib. Graphs can be exported as PNG files.

### 7. Laboratory Notebook
Stores experiment records in a SQLite database. Fields include: title, date, objective, apparatus, procedure, observations, calculations, and conclusion. Entries can be created, edited, and deleted.

### 8. Chemistry Quiz
35 multiple-choice questions covering periodic table, pH, titration, chemical reactions, formulas, molar mass, and basic concepts. Questions can be filtered by category and shuffled. Includes instant feedback, explanations, and a score summary.

### 9. PDF Report Generator
Generates formatted A4 PDF reports using ReportLab. Includes: application title, student name, experiment title, date, objective, theory, observations, calculations, results, and conclusion. Reports are saved to the `reports_output/` folder.

---

## Scientific Accuracy Notes

- All atomic masses are from IUPAC 2021 standard atomic weights.
- Titration curve is computed for the strong acid–strong base simplified model (complete dissociation). Real weak acid/base titrations differ.
- pH sample values are illustrative typical ranges. Actual values vary with temperature, concentration, and source.
- Reaction observations describe expected results from verified educational sources.
- **This software is a simulation tool. Values are not actual laboratory measurements.**

---

## Safety Notice

⚠ ChemLab is an educational simulation only. Never attempt chemical experiments without proper supervision, safety equipment, and a licensed laboratory. All reactions shown involve hazards in a real setting.

---

## Testing

1. **Molar Mass**: Enter `Ca(OH)2` → should give 74.093 g/mol
2. **Equation Balancer**: Enter `H2 + O2 -> H2O` → should give `2H2 + O2 → 2H2O`
3. **pH Calculator**: Enter pH = 3 → [H⁺] ≈ 1×10⁻³ mol/L
4. **Titration**: Set 0.1 mol/L HCl, 25 mL vs 0.1 mol/L NaOH → equivalence at ~25 mL
5. **Quiz**: Complete a 10-question quiz and verify scoring
6. **Notebook**: Create and save an entry, then reload it
7. **PDF**: Generate a report and open the saved PDF
8. **Graph**: Load "Titration Curve" sample and verify the S-shaped curve

---

*ChemLab v1.0 | Python Edition | B.Sc. Chemistry Academic Project*
