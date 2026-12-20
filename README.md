# ChemLab - Virtual Chemistry Laboratory

**Interactive Desktop Application for Chemistry Education**

Developed for Chanakya University - B.Sc. Chemistry Program

---

## 🎯 Overview

ChemLab is a comprehensive virtual chemistry laboratory built with Python, featuring 9 interactive modules for chemistry experiments, simulations, and educational tools.

### ✨ Features

- **9 Interactive Modules**
  - 🧪 Acid-Base Titration (M₁V₁=M₂V₂ calculator with live curve)
  - 🌡 pH Simulator (pH scale, indicators, H⁺ concentration)
  - ⚗️ Chemical Reaction Simulator (10 verified reactions with observations)
  - ⚖️ Molar Mass Calculator (IUPAC atomic masses, nested brackets)
  - ⚡ Chemical Equation Balancer (SVD linear algebra auto-balancing)
  - 📈 Scientific Graphs (line, scatter, bar charts, PNG export)
  - 📓 Laboratory Notebook (SQLite persistent storage)
  - ❓ Chemistry Quiz (35 questions with instant feedback)
  - 📄 Professional Lab Reports (A4 PDF generation)

- **Modern UI Design**
  - Chanakya University branding (Navy Blue & Gold)
  - Clean, responsive interface
  - Smooth animations and hover effects
  - Professional dashboard with statistics

- **Educational Focus**
  - Real-time calculations and visualizations
  - Step-by-step experiment guides
  - Safety warnings and best practices
  - Experiment history tracking

---

## 📦 Installation

### Prerequisites

- **Python 3.8+** (Download from [python.org](https://www.python.org/downloads/))
- **pip** (comes with Python)

### Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Samistha2006/virtual-chem-lab.git
   cd virtual-chem-lab
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   python main.py
   ```

---

## 🚀 Usage

### Starting the Application

```bash
python main.py
```

The application opens with a dashboard showing:
- Quick access cards to all 9 modules
- Laboratory statistics (experiments completed, quiz scores)
- Recent experiment history
- Safety notices

### Navigation

- Click any module card to open that experiment
- Use the top navigation buttons to switch between modules
- Access the Lab Notebook to view saved experiments
- Generate professional reports from the Reports module

---

## 📁 Project Structure

```
Virtual Chem Lab/
├── main.py                      # Application entry point
├── modules/                     # Feature modules
│   ├── dashboard.py            # Main dashboard
│   ├── titration.py            # Acid-base titration
│   ├── ph_simulator.py         # pH calculator
│   ├── reaction_simulator.py   # Chemical reactions
│   ├── molar_mass.py           # Molar mass calculator
│   ├── equation_balancer.py    # Equation balancer
│   ├── graphs.py               # Scientific graphing
│   ├── notebook.py             # Lab notebook
│   ├── quiz.py                 # Chemistry quiz
│   └── reports.py              # PDF report generator
├── utils/                       # Utilities
│   ├── theme.py                # UI theme (Chanakya colors)
│   ├── chemistry_engine.py     # Core chemistry logic
│   ├── storage.py              # SQLite database
│   └── pdf_generator.py        # PDF report generation
├── data/                        # Data files
│   ├── chemlab.db              # SQLite database
│   └── quiz_questions.json     # Quiz question bank
└── requirements.txt             # Python dependencies
```

---

## 🛠 Technology Stack

- **Python 3.8+** - Core language
- **CustomTkinter** - Modern UI framework
- **Tkinter** - GUI toolkit
- **NumPy** - Scientific computing & equation balancing
- **Matplotlib** - Data visualization & graphs
- **ReportLab** - PDF generation
- **SQLite3** - Local database
- **Pillow (PIL)** - Image processing

---

## 🎨 Design System

**Chanakya University Branding:**
- **Navy Blue** (`#002855`) - Primary color, backgrounds
- **Gold** (`#D4AF37`) - Accent color, highlights
- **White** - Text on dark backgrounds
- **Light Grey** - Secondary text

---

## ⚠️ Deployment Information

### ❌ **Cannot Deploy to Vercel**

**ChemLab is a Python desktop application** using Tkinter/CustomTkinter, which runs locally on your computer. **Vercel only hosts web applications** (React, Next.js, HTML/CSS/JS).

### ✅ **Distribution Options**

1. **GitHub Repository** (Current) ✓
   - Users clone and run with `python main.py`
   - Best for educational institutions
   - **Repository:** https://github.com/Samistha2006/virtual-chem-lab

2. **Standalone Executable** (Recommended for end-users)
   ```bash
   # Create Windows .exe file
   pip install pyinstaller
   pyinstaller --onefile --windowed --name ChemLab main.py
   ```
   - Distribute the `.exe` file from the `dist/` folder
   - Users double-click to run (no Python installation needed)

3. **Convert to Web App** (For Vercel/Web deployment)
   - **Option A:** Flask backend + HTML/CSS/JS frontend
   - **Option B:** Full rewrite in React.js + FastAPI
   - **Time:** 2-4 weeks of development
   - **Benefit:** Works on any device with a browser

4. **Alternative Desktop Distribution**
   - **Microsoft Store** (Windows app store)
   - **Snapcraft** (Linux)
   - **Google Drive / Dropbox** (share .exe files)

### 🌐 **If You Need a Web Version**

I can help you create a **Flask + React web version** that CAN be deployed to Vercel. This would include:
- Flask API backend (deployed to Render/Railway/Heroku)
- React frontend (deployed to Vercel)
- All 9 modules rewritten for web browsers
- Mobile-responsive design

**Let me know if you want me to create the web version!**

---

## 🧪 Module Details

### 1. Acid-Base Titration
- Interactive burette simulation
- Real-time M₁V₁ = M₂V₂ calculations
- Dynamic titration curve
- Endpoint detection

### 2. pH Simulator
- pH scale visualization (0-14)
- Indicator color changes
- H⁺ concentration calculations
- Acid/base strength comparison

### 3. Reaction Simulator
- 10 verified chemical reactions
- Visual observations (color changes, precipitates)
- Balanced equations
- Safety warnings

### 4. Molar Mass Calculator
- Parse complex chemical formulas
- Handle nested brackets: Ca(OH)₂, Al₂(SO₄)₃
- IUPAC atomic masses
- Detailed breakdown

### 5. Equation Balancer
- SVD-based linear algebra algorithm
- Auto-balance any chemical equation
- Step-by-step solution
- Validation checks

### 6. Scientific Graphs
- Line, scatter, bar charts
- Customizable axes and labels
- Export as PNG
- Multiple datasets

### 7. Lab Notebook
- Save experiment results
- SQLite persistent storage
- Search and filter
- Export history

### 8. Chemistry Quiz
- 35 multiple-choice questions
- Instant feedback
- Score tracking
- Topic coverage: acids/bases, stoichiometry, periodic table

### 9. Reports
- Professional A4 PDF generation
- Experiment documentation
- Chanakya University header
- Include graphs and data tables

---

## 📸 Screenshots

*(Add screenshots of your application here)*

---

## 🤝 Contributing

This project is part of Chanakya University's B.Sc. Chemistry program.

For contributions or issues:
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Open a Pull Request

---

## 📄 License

This project is for **educational purposes only**.

© 2024 Chanakya University - B.Sc. Chemistry Program

---

## 👨‍💻 Author

**Samistha**
- GitHub: [@Samistha2006](https://github.com/Samistha2006)
- Project: Virtual Chemistry Laboratory

---

## 🙏 Acknowledgments

- **Chanakya University** - For project support
- **Chemistry Department** - For educational guidance
- **Open Source Community** - For Python libraries

---

## 📞 Support

For questions or support:
- Open an issue on GitHub
- Contact: Chanakya University Chemistry Department

---

## 🔄 Version History

### v2.0 (Current) - Chanakya Theme Update
- ✨ Navy blue and gold university branding
- 🎨 Redesigned dashboard with modern UI
- 📊 Enhanced statistics cards
- 🔄 Smooth animations and hover effects

### v1.0 - Initial Release
- 🧪 All 9 chemistry modules
- 💾 SQLite database integration
- 📝 Lab notebook and reports
- ❓ Chemistry quiz system

---

**Happy Experimenting! 🧪✨**
