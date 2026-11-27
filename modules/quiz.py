"""
ChemLab – Chemistry Quiz  (Animated Game UI)
"""
import customtkinter as ctk
import tkinter as tk
import json, os, random, math

from utils.theme import *
from utils.storage import save_quiz_result, get_quiz_history
from utils.animations import ConfettiCanvas, TypewriterLabel

QUESTIONS_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'quiz_questions.json')
CATEGORIES = ["All","Periodic Table","pH","Titration","Chemical Reactions",
               "Chemical Formulas","Molar Mass","Basic Chemistry"]

_BF = (FONT_FAMILY, 11, "bold")
_NF = (FONT_FAMILY, 11)


class QuizPage(ctk.CTkFrame):
    def __init__(self, parent, navigate_callback):
        super().__init__(parent, fg_color=BG_DARK)
        self.navigate = navigate_callback
        with open(QUESTIONS_PATH, 'r', encoding='utf-8') as f:
            self._all_questions = json.load(f)
        self._questions    = []
        self._current_idx  = 0
        self._score        = 0
        self._answered     = {}
        self._option_buttons = []
        self._timer_job    = None
        self._timer_val    = 30
        self._confetti     = None
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color=CU_NAVY, corner_radius=0, height=50)
        hdr.pack(fill="x"); hdr.pack_propagate(False)
        self._hdr_c = tk.Canvas(hdr, bg=CU_NAVY, highlightthickness=0, height=50)
        self._hdr_c.pack(fill="both", expand=True)
        self._hdr_t = 0
        self._animate_hdr()

        self._body = ctk.CTkFrame(self, fg_color="transparent")
        self._body.pack(fill="both", expand=True, padx=12, pady=10)
        self._show_menu()

    def _animate_hdr(self):
        try:
            if not self.winfo_exists():
                return
        except Exception:
            return
        c = self._hdr_c
        c.delete("all")
        W = c.winfo_width() or 900; H = 50; t = self._hdr_t
        for x in range(0, W, 6):
            v = int(8 + abs(math.sin(t * 0.03 + x * 0.015)) * 12)
            c.create_line(x, 0, x, H, fill=f"#{v:02x}{v+10:02x}{v+30:02x}")
        c.create_text(22, H//2, text="Chemistry Quiz",
                      font=("Segoe UI", 16, "bold"), fill=CU_GOLD_LIGHT, anchor="w")
        c.create_text(220, H//2, text="35 questions | First-semester level",
                      font=("Segoe UI", 9), fill=CU_WHITE, anchor="w")
        self._hdr_t += 1
        self.after(50, self._animate_hdr)

    def _clear_body(self):
        if self._confetti:
            try: self._confetti.stop()
            except Exception: pass
            self._confetti = None
        if self._timer_job:
            try: self.after_cancel(self._timer_job)
            except Exception: pass
            self._timer_job = None
        for w in self._body.winfo_children():
            w.destroy()

    # ── Menu ─────────────────────────────────────────────────────────────────
    def _show_menu(self):
        self._clear_body()
        center = ctk.CTkFrame(self._body, fg_color="transparent")
        center.place(relx=0.5, rely=0.5, anchor="center")

        # Animated flask icon canvas
        flask_c = tk.Canvas(center, width=80, height=80,
                            bg=BG_DARK, highlightthickness=0)
        flask_c.pack()
        self._animate_menu_flask(flask_c)

        ctk.CTkLabel(center, text="Chemistry Quiz",
                     font=(FONT_FAMILY, 28, "bold"), text_color=ACCENT).pack(pady=4)
        ctk.CTkLabel(center, text="Test your first-semester chemistry knowledge!",
                     font=FONT_BODY, text_color=TEXT_SECONDARY).pack()

        opts = ctk.CTkFrame(center, fg_color=BG_CARD, corner_radius=CORNER,
                            border_color=BORDER, border_width=1)
        opts.pack(pady=20, padx=20)
        ctk.CTkLabel(opts, text="Quiz Settings", font=FONT_H3,
                     text_color=ACCENT).pack(pady=(14, 4))

        ctk.CTkLabel(opts, text="Category:", font=FONT_BODY,
                     text_color=TEXT_SECONDARY).pack()
        self._cat_var = ctk.StringVar(value="All")
        ctk.CTkComboBox(opts, values=CATEGORIES, variable=self._cat_var,
                        fg_color=BG_INPUT, button_color=ACCENT, border_color=BORDER,
                        dropdown_fg_color=CU_WHITE, text_color=TEXT_INPUT,
                        font=FONT_BODY, width=280).pack(pady=4)

        ctk.CTkLabel(opts, text="Number of Questions:", font=FONT_BODY,
                     text_color=TEXT_SECONDARY).pack()
        self._num_var = ctk.StringVar(value="10")
        ctk.CTkSegmentedButton(opts, values=["5","10","15","20","35"],
                               variable=self._num_var,
                               fg_color=BG_CARD2, selected_color=ACCENT,
                               selected_hover_color=ACCENT2,
                               unselected_color=BG_CARD2, text_color=TEXT_PRIMARY,
                               font=FONT_SMALL, width=280).pack(pady=4)

        self._shuffle_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(opts, text="Shuffle Questions", variable=self._shuffle_var,
                        font=FONT_BODY, text_color=TEXT_PRIMARY,
                        fg_color=ACCENT, hover_color=ACCENT2).pack(pady=4)

        ctk.CTkButton(opts, text="▶  Start Quiz", command=self._start_quiz,
                      **BTN_PRIMARY, font=_BF, height=38, width=280).pack(pady=(10, 4))
        ctk.CTkButton(opts, text="📊  Score History", command=self._show_history,
                      **BTN_SECONDARY, font=_NF, height=36, width=280).pack(pady=(0, 14))

    def _animate_menu_flask(self, canvas):
        def draw():
            try:
                if not canvas.winfo_exists():
                    return
            except Exception:
                return
            canvas.delete("all")
            t = getattr(canvas, '_t', 0); canvas._t = t + 1
            # Pulsing glow
            r = 30 + math.sin(t * 0.1) * 5
            v = int(30 + abs(math.sin(t * 0.1)) * 80)
            canvas.create_oval(40-r, 40-r, 40+r, 40+r,
                               fill=f"#00{v:02x}{min(255,v+40):02x}", outline="")
            canvas.create_text(40, 42, text="⚗", font=("Segoe UI", 32))
            canvas.after(50, draw)
        draw()

    # ── Quiz session ──────────────────────────────────────────────────────────
    def _start_quiz(self):
        cat = self._cat_var.get(); num = int(self._num_var.get())
        pool = (self._all_questions if cat == "All"
                else [q for q in self._all_questions if q.get("category") == cat])
        if not pool: pool = self._all_questions
        if self._shuffle_var.get(): random.shuffle(pool)
        self._questions = pool[:num]
        self._current_idx = 0; self._score = 0; self._answered = {}
        self._show_question()

    def _show_question(self):
        self._clear_body()
        q = self._questions[self._current_idx]
        idx = self._current_idx; total = len(self._questions)

        # Progress header
        prog_f = ctk.CTkFrame(self._body, fg_color=BG_CARD, corner_radius=0, height=36)
        prog_f.pack(fill="x", pady=(0, 8)); prog_f.pack_propagate(False)
        ctk.CTkLabel(prog_f, text=f"Question {idx+1} / {total}",
                     font=FONT_BODY, text_color=TEXT_SECONDARY).pack(side="left", padx=16)
        ctk.CTkLabel(prog_f, text=f"Score: {self._score}",
                     font=_BF, text_color=ACCENT_GREEN).pack(side="right", padx=16)
        prog = ctk.CTkProgressBar(prog_f, progress_color=ACCENT, fg_color=BG_CARD2,
                                  height=6, width=300)
        prog.pack(side="right", padx=8, pady=12)
        prog.set((idx + 1) / total)

        # Timer ring canvas
        self._timer_canvas = tk.Canvas(prog_f, width=30, height=30,
                                       bg=BG_CARD, highlightthickness=0)
        self._timer_canvas.pack(side="right", padx=8)
        self._timer_val = 30
        self._run_timer()

        # Category badge
        badge_row = ctk.CTkFrame(self._body, fg_color="transparent")
        badge_row.pack(fill="x", padx=16, pady=2)
        sc = {"Periodic Table": ACCENT, "pH": ACCENT_GREEN,
              "Titration": ACCENT2, "Chemical Reactions": ACCENT_YELLOW,
              "Chemical Formulas": ACCENT_PURPLE, "Molar Mass": ACCENT_TEAL,
              "Basic Chemistry": ACCENT_RED}.get(q.get("category",""), ACCENT)
        ctk.CTkLabel(badge_row, text=f"  {q.get('category','General')}  ",
                     font=(FONT_FAMILY, 9, "bold"), text_color=BG_DARK,
                     fg_color=sc, corner_radius=4).pack(side="left")

        # Question card — slide in from right
        q_outer = tk.Frame(self._body, bg=BG_DARK)
        q_outer.pack(fill="x", padx=16, pady=8)
        q_card = ctk.CTkFrame(q_outer, fg_color=BG_CARD2, corner_radius=10,
                              border_color=sc, border_width=2)
        q_card.pack(fill="x")
        ctk.CTkLabel(q_card, text=q["question"],
                     font=(FONT_FAMILY, 15, "bold"), text_color=TEXT_PRIMARY,
                     wraplength=760, justify="left").pack(padx=20, pady=20)

        # Slide-in animation
        self._body.update_idletasks()
        W = self._body.winfo_width() or 800
        q_card.place(in_=q_outer, x=W, y=0, relwidth=1)
        def slide_in(step=0):
            try:
                if not self.winfo_exists() or not q_card.winfo_exists():
                    return
            except Exception:
                return
            x = int(W * (1 - (step/8)))
            ease = int(W * ((1 - (step/8)) ** 2))
            try:
                q_card.place_configure(x=ease)
            except Exception:
                return
            if step < 8:
                self.after(20, lambda: slide_in(step+1))
            else:
                q_card.place_forget()
                q_card.pack(fill="x")
        slide_in()

        # Options
        opts_frame = ctk.CTkFrame(self._body, fg_color="transparent")
        opts_frame.pack(fill="x", padx=16)
        self._option_buttons = []
        prev_ans = self._answered.get(idx)
        for i, opt in enumerate(q["options"]):
            btn = ctk.CTkButton(opts_frame, text=opt, font=(FONT_FAMILY, 12),
                                text_color=TEXT_PRIMARY,
                                fg_color=BG_CARD, hover_color=BG_HOVER,
                                border_color=BORDER, border_width=1,
                                corner_radius=8, height=44, anchor="w",
                                command=lambda o=opt: self._select_answer(o))
            btn.pack(fill="x", pady=4)
            self._option_buttons.append((opt, btn))
        if prev_ans is not None:
            self._restore_answer(q, prev_ans)

        # Navigation
        nav = ctk.CTkFrame(self._body, fg_color="transparent")
        nav.pack(fill="x", padx=16, pady=8)
        if idx > 0:
            ctk.CTkButton(nav, text="Previous", command=self._prev_question,
                          **BTN_SECONDARY, font=_NF, height=36, width=120).pack(side="left")
        if idx < total - 1:
            ctk.CTkButton(nav, text="Next", command=self._next_question,
                          **BTN_SECONDARY, font=_NF, height=36, width=120).pack(side="right")
        else:
            ctk.CTkButton(nav, text="Finish Quiz", command=self._finish_quiz,
                          fg_color=ACCENT_GREEN, hover_color="#00CC7A",
                          text_color=BG_DARK, corner_radius=8,
                          font=_BF, height=36, width=140).pack(side="right")
        ctk.CTkButton(nav, text="Quit", command=self._show_menu,
                      **BTN_DANGER, font=_BF, height=36, width=80).pack(side="right", padx=8)

        self._feedback_frame = ctk.CTkFrame(self._body, fg_color="transparent")
        self._feedback_frame.pack(fill="x", padx=16, pady=4)

    def _run_timer(self):
        try:
            if not self.winfo_exists():
                return
        except Exception:
            return
        c = self._timer_canvas
        c.delete("all")
        t = self._timer_val
        # Arc
        angle = (t / 30) * 360
        col = ACCENT_GREEN if t > 15 else (ACCENT_YELLOW if t > 8 else ACCENT_RED)
        c.create_arc(3, 3, 27, 27, start=90, extent=-angle,
                     outline=col, fill="", width=3, style="arc")
        c.create_text(15, 15, text=str(t), font=("Consolas", 8, "bold"),
                      fill=col)
        if t > 0:
            self._timer_job = c.after(1000, self._tick_timer)

    def _tick_timer(self):
        self._timer_val = max(0, self._timer_val - 1)
        self._run_timer()

    def _select_answer(self, selected):
        idx = self._current_idx
        if idx in self._answered: return
        q = self._questions[idx]
        is_correct = (selected == q["answer"])
        if is_correct:
            self._score += 1
            self._flash_correct(selected)
        else:
            self._shake_wrong(selected)
        self._answered[idx] = selected
        self._restore_answer(q, selected)

    def _flash_correct(self, opt):
        for o, btn in self._option_buttons:
            if o == opt:
                def flash(btn=btn, times=0):
                    try:
                        if not btn.winfo_exists(): return
                    except Exception: return
                    btn.configure(fg_color=ACCENT_GREEN if times % 2 == 0 else BG_CARD)
                    if times < 5:
                        self.after(120, lambda: flash(btn, times+1))
                self.after(0, flash)

    def _shake_wrong(self, opt):
        for o, btn in self._option_buttons:
            if o == opt:
                orig_x = btn.winfo_x()
                def shake(btn=btn, step=0, ox=orig_x):
                    try:
                        if not btn.winfo_exists(): return
                    except Exception: return
                    offsets = [8, -8, 6, -6, 4, -4, 0]
                    if step < len(offsets):
                        try: btn.place_configure(x=ox + offsets[step])
                        except Exception: pass
                        self.after(50, lambda: shake(btn, step+1, ox))
                self.after(0, shake)

    def _restore_answer(self, q, selected):
        correct = q["answer"]
        if self._timer_job:
            try: self.after_cancel(self._timer_job)
            except Exception: pass
        for opt, btn in self._option_buttons:
            if opt == correct:
                btn.configure(fg_color=ACCENT_GREEN, text_color=BG_DARK,
                              border_color=ACCENT_GREEN)
            elif opt == selected and opt != correct:
                btn.configure(fg_color=ACCENT_RED, text_color="#FFFFFF",
                              border_color=ACCENT_RED)
            btn.configure(state="disabled")

        for w in self._feedback_frame.winfo_children(): w.destroy()
        is_ok = (selected == correct)
        result = "Correct!" if is_ok else f"Incorrect. Answer: {correct}"
        rc = ACCENT_GREEN if is_ok else ACCENT_RED
        fb = ctk.CTkFrame(self._feedback_frame, fg_color=BG_CARD2,
                          corner_radius=8, border_color=rc, border_width=1)
        fb.pack(fill="x")
        ctk.CTkLabel(fb, text=result, font=_BF, text_color=rc).pack(anchor="w", padx=12, pady=(8,2))
        ctk.CTkLabel(fb, text=q.get("explanation",""),
                     font=FONT_BODY, text_color=TEXT_SECONDARY,
                     wraplength=760, justify="left").pack(anchor="w", padx=12, pady=(0,8))

    def _next_question(self):
        if self._current_idx < len(self._questions)-1:
            self._current_idx += 1; self._show_question()

    def _prev_question(self):
        if self._current_idx > 0:
            self._current_idx -= 1; self._show_question()

    def _finish_quiz(self):
        total = len(self._questions)
        score = sum(1 for i, a in self._answered.items()
                    if a == self._questions[i]["answer"])
        pct   = round(score / total * 100, 1) if total > 0 else 0
        save_quiz_result(score, total)
        self._show_summary(score, total, pct)

    # ── Summary ───────────────────────────────────────────────────────────────
    def _show_summary(self, score, total, pct):
        self._clear_body()

        # Confetti for good scores
        if pct >= 60:
            conf = ConfettiCanvas(self._body, bg=BG_DARK, highlightthickness=0)
            conf.place(x=0, y=0, relwidth=1, relheight=1)
            self._confetti = conf
            self.after(200, conf.start)

        scroll = ctk.CTkScrollableFrame(self._body, fg_color="transparent")
        scroll.pack(fill="both", expand=True)

        if pct >= 80:   grade, gc, em = "Excellent!",        ACCENT_GREEN,  "🏆"
        elif pct >= 60: grade, gc, em = "Good Work!",        ACCENT_YELLOW, "⭐"
        elif pct >= 40: grade, gc, em = "Keep Practising",   ACCENT2,       "📚"
        else:           grade, gc, em = "Needs Improvement", ACCENT_RED,    "💪"

        banner = ctk.CTkFrame(scroll, fg_color=BG_CARD2, corner_radius=10,
                              border_color=gc, border_width=2)
        banner.pack(fill="x", padx=16, pady=(14, 8))

        # Animated score counter
        score_lbl = ctk.CTkLabel(banner, text=em, font=(FONT_FAMILY, 48))
        score_lbl.pack(pady=(14, 0))
        ctk.CTkLabel(banner, text=grade,
                     font=(FONT_FAMILY, 22, "bold"), text_color=gc).pack()

        self._score_display = ctk.CTkLabel(banner, text="0 / " + str(total),
                                           font=(FONT_FAMILY, 36, "bold"),
                                           text_color=ACCENT)
        self._score_display.pack(pady=4)
        self._animate_score_count(0, score, total)

        ctk.CTkLabel(banner, text=f"{pct}%",
                     font=(FONT_FAMILY, 18, "bold"), text_color=gc).pack(pady=(0, 14))

        # Category breakdown
        cat_counts = {}
        for idx, ans in self._answered.items():
            q = self._questions[idx]; cat = q.get("category","General")
            ok = (ans == q["answer"])
            if cat not in cat_counts: cat_counts[cat] = [0, 0]
            cat_counts[cat][0] += (1 if ok else 0); cat_counts[cat][1] += 1

        if cat_counts:
            ctk.CTkLabel(scroll, text="Performance by Category",
                         font=FONT_H3, text_color=ACCENT).pack(anchor="w", padx=16, pady=4)
            cf = ctk.CTkFrame(scroll, fg_color=BG_CARD, corner_radius=CORNER,
                              border_color=BORDER, border_width=1)
            cf.pack(fill="x", padx=16, pady=4)
            for cat, (c, t) in sorted(cat_counts.items()):
                r = ctk.CTkFrame(cf, fg_color="transparent"); r.pack(fill="x", padx=12, pady=4)
                r.columnconfigure(1, weight=1)
                p = round(c / t * 100)
                col = ACCENT_GREEN if p >= 70 else (ACCENT_YELLOW if p >= 40 else ACCENT_RED)
                ctk.CTkLabel(r, text=cat, font=FONT_BODY, text_color=TEXT_PRIMARY,
                             width=180, anchor="w").grid(row=0, column=0, sticky="w")
                ctk.CTkLabel(r, text=f"{c}/{t} ({p}%)", font=(FONT_MONO,10),
                             text_color=col, width=100, anchor="e").grid(row=0, column=2, sticky="e")
                bar = ctk.CTkProgressBar(r, progress_color=col, fg_color=BG_CARD2, height=8)
                bar.grid(row=0, column=1, sticky="ew", padx=8)
                bar.set(c / t)

        # Question review
        ctk.CTkLabel(scroll, text="Question Review",
                     font=FONT_H3, text_color=ACCENT).pack(anchor="w", padx=16, pady=(10, 4))
        for idx, q in enumerate(self._questions):
            ans   = self._answered.get(idx, "(skipped)")
            is_ok = (ans == q["answer"])
            bc    = ACCENT_GREEN if is_ok else ACCENT_RED
            card  = ctk.CTkFrame(scroll, fg_color=BG_CARD, corner_radius=8,
                                 border_color=bc, border_width=1)
            card.pack(fill="x", padx=16, pady=3)
            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(padx=12, pady=8, fill="x")
            ctk.CTkLabel(inner, text=f"Q{idx+1}: {q['question']}",
                         font=(FONT_FAMILY, 10, "bold"), text_color=TEXT_PRIMARY,
                         wraplength=750, justify="left").pack(anchor="w")
            tick = "Correct" if is_ok else "Wrong"
            ctk.CTkLabel(inner,
                         text=f"{tick}  |  Your answer: {ans}  |  Correct: {q['answer']}",
                         font=FONT_SMALL, text_color=bc).pack(anchor="w")
            ctk.CTkLabel(inner, text=q.get("explanation",""),
                         font=FONT_SMALL, text_color=TEXT_SECONDARY,
                         wraplength=750, justify="left").pack(anchor="w")

        btns = ctk.CTkFrame(scroll, fg_color="transparent"); btns.pack(pady=16)
        ctk.CTkButton(btns, text="Retake Quiz", command=self._start_quiz,
                      **BTN_PRIMARY, font=_BF, height=36, width=140).pack(side="left", padx=8)
        ctk.CTkButton(btns, text="Main Menu", command=self._show_menu,
                      **BTN_SECONDARY, font=_NF, height=36, width=130).pack(side="left", padx=8)

    def _animate_score_count(self, current, target, total, steps=20):
        try:
            if not self.winfo_exists() or not hasattr(self, "_score_display"):
                return
        except Exception:
            return
        self._score_display.configure(text=f"{current} / {total}")
        if current < target:
            self.after(80, lambda: self._animate_score_count(
                min(current+1, target), target, total, steps-1))

    # ── History ───────────────────────────────────────────────────────────────
    def _show_history(self):
        self._clear_body()
        ctk.CTkLabel(self._body, text="Quiz Score History",
                     font=FONT_H2, text_color=ACCENT).pack(anchor="w", padx=16, pady=12)
        history = get_quiz_history(limit=20)
        if not history:
            ctk.CTkLabel(self._body, text="No quiz results yet.",
                         font=FONT_BODY, text_color=TEXT_SECONDARY).pack(pady=40)
        else:
            table = ctk.CTkFrame(self._body, fg_color=BG_CARD, corner_radius=CORNER,
                                 border_color=BORDER, border_width=1)
            table.pack(fill="x", padx=16)
            hdr_row = ctk.CTkFrame(table, fg_color=BG_HOVER); hdr_row.pack(fill="x")
            for txt in ["#","Score","Total","Percentage","Date"]:
                ctk.CTkLabel(hdr_row, text=txt, font=(FONT_FAMILY,10,"bold"),
                             text_color=ACCENT, width=120, anchor="w").pack(side="left",padx=8,pady=6)
            for i, r in enumerate(history):
                row = ctk.CTkFrame(table, fg_color=BG_CARD if i%2==0 else BG_CARD2)
                row.pack(fill="x")
                col = ACCENT_GREEN if r["percentage"] >= 60 else ACCENT_RED
                for val, w in [(str(i+1),120),(str(r["score"]),120),(str(r["total"]),120),
                               (f"{r['percentage']}%",120),(r["performed_at"][:16],120)]:
                    ctk.CTkLabel(row, text=val, font=FONT_MONO_SM,
                                 text_color=col if "%" in val else TEXT_PRIMARY,
                                 width=w, anchor="w").pack(side="left",padx=8,pady=5)

        ctk.CTkButton(self._body, text="Back", command=self._show_menu,
                      **BTN_SECONDARY, font=_NF, height=36, width=120).pack(anchor="w",padx=16,pady=12)
