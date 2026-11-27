"""
ChemLab – Animation Engine
All canvas-based animations. Pure tkinter + after() only.
"""
import tkinter as tk
import math
import random
import customtkinter as ctk


# ── Bubble Canvas ─────────────────────────────────────────────────────────────
class BubbleCanvas(tk.Canvas):
    """Animated rising bubbles background."""

    COLORS = ["#00D4FF", "#00FFD4", "#00FF9C", "#0099BB", "#007A99",
              "#004466", "#003355", "#002244"]

    def __init__(self, parent, num_bubbles=18, speed=1, **kw):
        kw.setdefault("highlightthickness", 0)
        kw.setdefault("bd", 0)
        super().__init__(parent, **kw)
        self._num   = num_bubbles
        self._speed = speed
        self._bubbles = []
        self._running = False
        self.bind("<Configure>", self._on_resize)

    def _on_resize(self, event=None):
        self._W = self.winfo_width()  or 400
        self._H = self.winfo_height() or 300
        if not self._bubbles:
            self._spawn_all()

    def _spawn_all(self):
        self._bubbles = []
        for _ in range(self._num):
            self._bubbles.append(self._make_bubble(start_anywhere=True))

    def _make_bubble(self, start_anywhere=False):
        W = getattr(self, "_W", 400)
        H = getattr(self, "_H", 300)
        r   = random.randint(3, 10)
        x   = random.randint(r, max(r+1, W - r))
        y   = random.randint(r, H - r) if start_anywhere else H + r + random.randint(0, 60)
        col = random.choice(self.COLORS)
        alpha_step = random.uniform(0.005, 0.02)
        return {"x": x, "y": y, "r": r, "col": col,
                "speed": random.uniform(0.4, 1.4) * self._speed,
                "wobble": random.uniform(0, math.pi * 2),
                "wobble_speed": random.uniform(0.02, 0.06),
                "alpha_step": alpha_step, "alpha": random.uniform(0.1, 0.5)}

    def start(self):
        self._running = True
        self.after(20, self._tick)

    def stop(self):
        self._running = False

    def _tick(self):
        if not self._running:
            return
        try:
            if not self.winfo_exists():
                return
        except Exception:
            return

        W = getattr(self, "_W", self.winfo_width())  or 400
        H = getattr(self, "_H", self.winfo_height()) or 300
        self._W = W; self._H = H

        self.delete("bubble")
        for b in self._bubbles:
            b["wobble"] += b["wobble_speed"]
            b["x"]  += math.sin(b["wobble"]) * 0.5
            b["y"]  -= b["speed"]
            b["alpha"] = min(0.6, b["alpha"] + b["alpha_step"] * 0.1)

            if b["y"] < -b["r"] * 2:
                b.update(self._make_bubble())
                continue

            x, y, r = b["x"], b["y"], b["r"]
            # outer glow
            self.create_oval(x-r-2, y-r-2, x+r+2, y+r+2,
                             outline=b["col"], width=1,
                             fill="", stipple="gray12", tags="bubble")
            # inner circle
            self.create_oval(x-r, y-r, x+r, y+r,
                             outline=b["col"], width=1,
                             fill="", tags="bubble")
            # shine dot
            sr = max(1, r // 3)
            self.create_oval(x-r+sr, y-r+sr, x-r+sr*2, y-r+sr*2,
                             fill=b["col"], outline="", tags="bubble")

        self.after(30, self._tick)


# ── Flask Animation ───────────────────────────────────────────────────────────
class FlaskAnimation(tk.Canvas):
    """Animated conical flask with rising liquid, bubbles and steam."""

    def __init__(self, parent, width=180, height=240, **kw):
        kw.setdefault("highlightthickness", 0)
        kw.setdefault("bd", 0)
        super().__init__(parent, width=width, height=height, **kw)
        self._W = width
        self._H = height
        self._level    = 0.55          # 0.0 (empty) → 1.0 (full)
        self._target   = 0.55
        self._color    = "#1A6BB5"
        self._tgt_col  = "#1A6BB5"
        self._running  = False
        self._bubbles  = []
        self._steam    = []
        self._drip_y   = None
        self._drip_active = False
        self._tick_count  = 0
        self._init_bubbles()
        self._init_steam()

    def _init_bubbles(self):
        for _ in range(6):
            self._bubbles.append({
                "x": random.uniform(0.3, 0.7),
                "y": random.uniform(0.1, 0.9),
                "r": random.randint(2, 5),
                "speed": random.uniform(0.003, 0.008)
            })

    def _init_steam(self):
        for i in range(4):
            self._steam.append({
                "x": 0.4 + i * 0.07,
                "y": 0.0,
                "phase": random.uniform(0, math.pi * 2),
                "speed": random.uniform(0.008, 0.015),
                "alpha": 0
            })

    def set_level(self, level):
        self._target = max(0.0, min(1.0, level))

    def set_color(self, color):
        self._tgt_col = color

    def start_drip(self):
        self._drip_active = True
        self._drip_y = 0.0

    def stop_drip(self):
        self._drip_active = False
        self._drip_y = None

    def start(self):
        self._running = True
        self.after(40, self._tick)

    def stop(self):
        self._running = False

    def _lerp_color(self, c1, c2, t):
        try:
            r1,g1,b1 = int(c1[1:3],16), int(c1[3:5],16), int(c1[5:7],16)
            r2,g2,b2 = int(c2[1:3],16), int(c2[3:5],16), int(c2[5:7],16)
            r = int(r1 + (r2-r1)*t)
            g = int(g1 + (g2-g1)*t)
            b = int(b1 + (b2-b1)*t)
            return f"#{r:02x}{g:02x}{b:02x}"
        except Exception:
            return c2

    def _tick(self):
        if not self._running:
            return
        try:
            if not self.winfo_exists():
                return
        except Exception:
            return

        self._tick_count += 1
        # Smooth level
        self._level += (self._target - self._level) * 0.05
        # Smooth colour
        self._color = self._lerp_color(self._color, self._tgt_col, 0.05)

        self._draw()
        self.after(40, self._tick)

    def _draw(self):
        self.delete("all")
        W, H = self._W, self._H
        t = self._tick_count

        # ── Flask geometry ────────────────────────────────────────────────
        neck_x1 = W * 0.38; neck_x2 = W * 0.62
        neck_y1 = H * 0.08; neck_y2 = H * 0.30
        body_xl  = W * 0.08; body_xr  = W * 0.92
        body_y   = H * 0.88

        # ── Liquid fill ───────────────────────────────────────────────────
        fill_top  = neck_y2 + (body_y - neck_y2) * (1.0 - self._level)
        liq_color = self._color

        # Clip liquid to flask shape via polygon
        if self._level > 0.01:
            # Build fill polygon inside flask walls
            pts = []
            steps = 20
            for i in range(steps + 1):
                frac = i / steps
                x = neck_x1 + (body_xl - neck_x1) * frac
                y = neck_y2 + (body_y - neck_y2) * frac
                # only add points below the fill line
                if y >= fill_top:
                    pts += [x, y]
            # right side
            for i in range(steps, -1, -1):
                frac = i / steps
                x = neck_x2 + (body_xr - neck_x2) * frac
                y = neck_y2 + (body_y - neck_y2) * frac
                if y >= fill_top:
                    pts += [x, y]
            if len(pts) >= 6:
                self.create_polygon(pts, fill=liq_color, outline="", smooth=True)

            # Surface shimmer
            if fill_top > neck_y2:
                xl_at_top = neck_x1 + (body_xl - neck_x1) * ((fill_top - neck_y2) / (body_y - neck_y2))
                xr_at_top = neck_x2 + (body_xr - neck_x2) * ((fill_top - neck_y2) / (body_y - neck_y2))
                wave_y = fill_top + math.sin(t * 0.15) * 2
                self.create_line(xl_at_top, wave_y, xr_at_top, wave_y,
                                 fill="#AAEEFF", width=2, smooth=True)

        # ── Bubbles inside liquid ─────────────────────────────────────────
        for b in self._bubbles:
            b["y"] -= b["speed"]
            if b["y"] < (1.0 - self._level) or b["y"] < 0:
                b["y"] = 0.98
                b["x"] = random.uniform(0.3, 0.7)
            # map to canvas coords
            frac_x = b["x"]
            frac_y = b["y"]
            cx = body_xl + (body_xr - body_xl) * frac_x
            cy = neck_y2 + (body_y - neck_y2) * frac_y
            # only draw if inside liquid
            if cy >= fill_top and self._level > 0.05:
                r = b["r"]
                self.create_oval(cx-r, cy-r, cx+r, cy+r,
                                 outline="#AAFFFF", width=1, fill="")

        # ── Flask outline ─────────────────────────────────────────────────
        # Body outline
        self.create_polygon(
            neck_x1, neck_y2,
            body_xl,  body_y,
            body_xr,  body_y,
            neck_x2, neck_y2,
            outline="#00D4FF", fill="", width=2, smooth=False)
        # Base line
        self.create_line(body_xl, body_y, body_xr, body_y,
                         fill="#00D4FF", width=2)
        # Neck
        self.create_rectangle(neck_x1, neck_y1+10, neck_x2, neck_y2,
                               outline="#00D4FF", fill="", width=2)
        # Mouth
        self.create_rectangle(neck_x1-6, neck_y1, neck_x2+6, neck_y1+12,
                               outline="#00D4FF", fill="#0A1628", width=2)
        # Graduation marks
        for i in range(1, 4):
            gy = neck_y2 + (body_y - neck_y2) * (i / 4)
            gl = body_xl + (body_xr - body_xl) * (i / 4) * 0.1
            self.create_line(body_xl + gl, gy, body_xl + gl + 10, gy,
                             fill="#00D4FF", width=1)

        # ── Steam above mouth ─────────────────────────────────────────────
        for s in self._steam:
            s["y"] -= s["speed"]
            s["phase"] += 0.08
            if s["y"] < -0.15:
                s["y"] = 0.0
            ox = W * s["x"] + math.sin(s["phase"]) * 6
            oy = neck_y1 - s["y"] * H * 0.4
            alpha_v = max(0, min(1, -s["y"] * 6 + 0.5))
            if alpha_v > 0.1:
                self.create_line(ox, oy, ox + math.sin(s["phase"]+1)*4,
                                 oy - 10, fill="#AACCFF",
                                 width=1, smooth=True)

        # ── Drip animation ────────────────────────────────────────────────
        if self._drip_active and self._drip_y is not None:
            self._drip_y += 0.025
            if self._drip_y > 1.0:
                self._drip_y = 0.0
            dripx = W * 0.5
            dripy = neck_y1 + self._drip_y * (neck_y2 - neck_y1 + 30)
            self.create_oval(dripx-3, dripy-5, dripx+3, dripy+5,
                             fill="#00D4FF", outline="")


# ── Particle Field ────────────────────────────────────────────────────────────
class ParticleField(tk.Canvas):
    """Floating molecule-like dots with connection lines."""

    def __init__(self, parent, num=30, **kw):
        kw.setdefault("highlightthickness", 0)
        kw.setdefault("bd", 0)
        super().__init__(parent, **kw)
        self._num     = num
        self._particles = []
        self._running   = False
        self.bind("<Configure>", self._on_resize)

    def _on_resize(self, event=None):
        self._W = self.winfo_width()  or 400
        self._H = self.winfo_height() or 300
        if not self._particles:
            self._spawn()

    def _spawn(self):
        W = getattr(self, "_W", 400)
        H = getattr(self, "_H", 300)
        self._particles = []
        for _ in range(self._num):
            self._particles.append({
                "x": random.uniform(0, W),
                "y": random.uniform(0, H),
                "vx": random.uniform(-0.3, 0.3),
                "vy": random.uniform(-0.3, 0.3),
                "r": random.randint(1, 3),
                "col": random.choice(["#004466","#003355","#002244","#005577"])
            })

    def start(self):
        self._running = True
        self.after(40, self._tick)

    def stop(self):
        self._running = False

    def _tick(self):
        if not self._running:
            return
        try:
            if not self.winfo_exists():
                return
        except Exception:
            return

        W = getattr(self, "_W", self.winfo_width())  or 400
        H = getattr(self, "_H", self.winfo_height()) or 300
        self._W = W; self._H = H

        self.delete("all")
        for p in self._particles:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            if p["x"] < 0 or p["x"] > W: p["vx"] *= -1
            if p["y"] < 0 or p["y"] > H: p["vy"] *= -1

        # draw connections
        for i, a in enumerate(self._particles):
            for b in self._particles[i+1:]:
                dist = math.hypot(a["x"]-b["x"], a["y"]-b["y"])
                if dist < 80:
                    self.create_line(a["x"], a["y"], b["x"], b["y"],
                                     fill="#003355", width=1)

        # draw dots
        for p in self._particles:
            r = p["r"]
            self.create_oval(p["x"]-r, p["y"]-r, p["x"]+r, p["y"]+r,
                             fill=p["col"], outline="")

        self.after(40, self._tick)


# ── Typewriter Label ──────────────────────────────────────────────────────────
class TypewriterLabel(ctk.CTkLabel):
    """Label that types text in character by character."""

    def animate(self, full_text, speed_ms=35, done_callback=None):
        self._full   = full_text
        self._speed  = speed_ms
        self._done_cb = done_callback
        self._pos    = 0
        self.configure(text="")
        self._step()

    def _step(self):
        try:
            if not self.winfo_exists():
                return
        except Exception:
            return
        if self._pos <= len(self._full):
            self.configure(text=self._full[:self._pos])
            self._pos += 1
            self.after(self._speed, self._step)
        else:
            if self._done_cb:
                self._done_cb()


# ── Pulsing Dot ───────────────────────────────────────────────────────────────
class PulsingDot(tk.Canvas):
    """A dot that pulses between bright and dim."""

    def __init__(self, parent, size=14, color="#00FF9C", **kw):
        kw.setdefault("highlightthickness", 0)
        kw.setdefault("bd", 0)
        super().__init__(parent, width=size, height=size, **kw)
        self._size    = size
        self._color   = color
        self._bright  = True
        self._running = False
        self._draw(bright=True)

    def set_color(self, color):
        self._color = color
        self._draw(self._bright)

    def _draw(self, bright):
        self.delete("all")
        s = self._size
        r = s // 2
        # glow ring
        if bright:
            self.create_oval(1, 1, s-1, s-1,
                             outline=self._color, fill="", width=1)
        # core dot
        pad = 3 if bright else 4
        self.create_oval(pad, pad, s-pad, s-pad,
                         fill=self._color if bright else "#1A3A5F",
                         outline="")

    def start(self):
        self._running = True
        self.after(600, self._pulse)

    def stop(self):
        self._running = False

    def _pulse(self):
        if not self._running:
            return
        try:
            if not self.winfo_exists():
                return
        except Exception:
            return
        self._bright = not self._bright
        self._draw(self._bright)
        self.after(600, self._pulse)


# ── Glow Frame ────────────────────────────────────────────────────────────────
class GlowFrame(tk.Frame):
    """Frame with an animated glowing border drawn on a canvas overlay."""

    def __init__(self, parent, color="#00D4FF", **kw):
        super().__init__(parent, **kw)
        self._color   = color
        self._bright  = 0.3
        self._dir     = 1
        self._running = False

    def start(self):
        self._running = True
        self._pulse()

    def stop(self):
        self._running = False

    def _pulse(self):
        if not self._running:
            return
        try:
            if not self.winfo_exists():
                return
        except Exception:
            return
        self._bright += self._dir * 0.04
        if self._bright >= 1.0: self._dir = -1
        if self._bright <= 0.2: self._dir  = 1
        v = int(self._bright * 255)
        try:
            r = int(self._color[1:3], 16)
            g = int(self._color[3:5], 16)
            b = int(self._color[5:7], 16)
            dim = f"#{min(r,v):02x}{min(g,v):02x}{min(b,v):02x}"
            self.configure(bg=dim)
        except Exception:
            pass
        self.after(60, self._pulse)


# ── Atom Orbits Canvas ────────────────────────────────────────────────────────
class AtomCanvas(tk.Canvas):
    """Animated atom with orbiting electrons."""

    def __init__(self, parent, symbol="H", num_electrons=1,
                 width=160, height=160, **kw):
        kw.setdefault("highlightthickness", 0)
        kw.setdefault("bd", 0)
        super().__init__(parent, width=width, height=height, **kw)
        self._W  = width
        self._H  = height
        self._sym = symbol
        self._num = min(num_electrons, 8)
        self._t   = 0
        self._running = False

    def start(self):
        self._running = True
        self.after(40, self._tick)

    def stop(self):
        self._running = False

    def _tick(self):
        if not self._running:
            return
        try:
            if not self.winfo_exists():
                return
        except Exception:
            return
        self._t += 0.06
        self._draw()
        self.after(40, self._tick)

    def _draw(self):
        self.delete("all")
        cx, cy = self._W // 2, self._H // 2
        t = self._t

        # Orbits (3 rings at different angles)
        for i, (rx, ry, angle) in enumerate(
                [(55, 20, 0), (40, 15, 60), (45, 18, 120)]):
            # Draw ellipse orbit
            self._draw_ellipse_orbit(cx, cy, rx, ry,
                                     math.radians(angle), "#003355")

        # Nucleus glow
        for r, col in [(22, "#001A33"), (16, "#002244"), (11, "#003366")]:
            self.create_oval(cx-r, cy-r, cx+r, cy+r, fill=col, outline="")
        self.create_oval(cx-9, cy-9, cx+9, cy+9,
                         fill="#004488", outline="#00D4FF", width=1)
        # Symbol
        self.create_text(cx, cy, text=self._sym,
                         fill="#00D4FF", font=("Consolas", 10, "bold"))

        # Electrons orbiting
        orbits = [(55, 20, 0), (40, 15, 60), (45, 18, 120)]
        speeds = [1.0, 1.4, 0.8]
        for i in range(self._num):
            ox, oy_r, ang = orbits[i % 3]
            speed = speeds[i % 3]
            angle_rad = math.radians(ang)
            et = t * speed + (i * math.pi * 2 / max(1, self._num))
            # Rotate orbit
            ex = cx + ox * math.cos(et) * math.cos(angle_rad) \
                     - oy_r * math.sin(et) * math.sin(angle_rad)
            ey = cy + ox * math.cos(et) * math.sin(angle_rad) \
                     + oy_r * math.sin(et) * math.cos(angle_rad)
            # Glow
            self.create_oval(ex-5, ey-5, ex+5, ey+5,
                             fill="", outline="#00D4FF", width=1)
            self.create_oval(ex-3, ey-3, ex+3, ey+3,
                             fill="#00D4FF", outline="")

    def _draw_ellipse_orbit(self, cx, cy, rx, ry, angle, color):
        """Draw a rotated ellipse using line segments."""
        pts = []
        for i in range(37):
            theta = math.radians(i * 10)
            x = rx * math.cos(theta)
            y = ry * math.sin(theta)
            # rotate
            rx2 = x * math.cos(angle) - y * math.sin(angle)
            ry2 = x * math.sin(angle) + y * math.cos(angle)
            pts.append((cx + rx2, cy + ry2))
        for i in range(len(pts)-1):
            self.create_line(pts[i][0], pts[i][1],
                             pts[i+1][0], pts[i+1][1],
                             fill=color, width=1)


# ── Confetti Canvas ───────────────────────────────────────────────────────────
class ConfettiCanvas(tk.Canvas):
    """Confetti rain for quiz success screen."""

    COLORS = ["#00D4FF","#00FF9C","#FFD700","#FF4757",
              "#00FFD4","#FFB300","#A855F7","#FFFFFF"]

    def __init__(self, parent, **kw):
        kw.setdefault("highlightthickness", 0)
        super().__init__(parent, **kw)
        self._pieces  = []
        self._running = False
        self.bind("<Configure>", self._on_resize)

    def _on_resize(self, event=None):
        self._W = self.winfo_width()  or 600
        self._H = self.winfo_height() or 400

    def start(self):
        self._running = True
        self._W = self.winfo_width()  or 600
        self._H = self.winfo_height() or 400
        for _ in range(60):
            self._pieces.append(self._make())
        self.after(30, self._tick)

    def _make(self):
        W = getattr(self, "_W", 600)
        return {
            "x": random.uniform(0, W),
            "y": random.uniform(-200, 0),
            "w": random.randint(6, 14),
            "h": random.randint(4, 8),
            "vx": random.uniform(-1, 1),
            "vy": random.uniform(2, 5),
            "rot": random.uniform(0, 360),
            "rot_speed": random.uniform(-4, 4),
            "col": random.choice(self.COLORS),
        }

    def stop(self):
        self._running = False
        self.delete("all")
        self._pieces = []

    def _tick(self):
        if not self._running:
            return
        try:
            if not self.winfo_exists():
                return
        except Exception:
            return

        H = getattr(self, "_H", 400)
        W = getattr(self, "_W", 600)
        self.delete("all")

        for p in self._pieces:
            p["x"]   += p["vx"]
            p["y"]   += p["vy"]
            p["rot"] += p["rot_speed"]
            if p["y"] > H + 20:
                p.update(self._make())
                p["y"] = -20

            # Draw rotated rectangle approximation
            cx, cy = p["x"], p["y"]
            r = math.radians(p["rot"])
            hw, hh = p["w"]/2, p["h"]/2
            corners = [(-hw,-hh),(hw,-hh),(hw,hh),(-hw,hh)]
            pts = []
            for ox, oy in corners:
                px = cx + ox*math.cos(r) - oy*math.sin(r)
                py = cy + ox*math.sin(r) + oy*math.cos(r)
                pts += [px, py]
            self.create_polygon(pts, fill=p["col"], outline="")

        self.after(30, self._tick)


# ── Reaction Animation Canvas ─────────────────────────────────────────────────
class ReactionCanvas(tk.Canvas):
    """Animated molecules drifting toward arrow then products appear."""

    def __init__(self, parent, reactants=None, products=None, **kw):
        kw.setdefault("highlightthickness", 0)
        super().__init__(parent, **kw)
        self._reactants = reactants or ["A", "B"]
        self._products  = products  or ["AB"]
        self._t         = 0
        self._phase     = 0   # 0=approach 1=flash 2=products
        self._running   = False

    def set_reaction(self, reactants, products):
        self._reactants = reactants[:3]
        self._products  = products[:3]
        self._t = 0; self._phase = 0

    def start(self):
        self._running = True
        self.after(40, self._tick)

    def stop(self):
        self._running = False

    def _tick(self):
        if not self._running:
            return
        try:
            if not self.winfo_exists():
                return
        except Exception:
            return
        self._t += 1
        if self._t > 120: self._t = 0; self._phase = 0
        elif self._t > 90: self._phase = 2
        elif self._t > 70: self._phase = 1
        self._draw()
        self.after(40, self._tick)

    def _draw(self):
        self.delete("all")
        W = self.winfo_width() or 500
        H = self.winfo_height() or 100
        cx, cy = W // 2, H // 2
        t = self._t

        # Arrow
        glow = abs(math.sin(t * 0.1))
        gcol = f"#{int(0+glow*0):02x}{int(180+glow*75):02x}{int(180+glow*75):02x}"
        self.create_line(cx-30, cy, cx+30, cy, fill=gcol, width=3)
        self.create_polygon(cx+30, cy, cx+20, cy-6, cx+20, cy+6,
                            fill=gcol, outline="")

        # Reactants approach arrow
        progress = min(1.0, t / 70) if self._phase < 2 else 1.0
        for i, label in enumerate(self._reactants):
            base_x = W * 0.15 + i * 55
            target_x = cx - 70 - i * 20
            x = base_x + (target_x - base_x) * progress
            y = cy + (i - len(self._reactants)//2) * 22
            col_cycle = ["#00D4FF","#00FF9C","#FFB300"][i % 3]
            self.create_oval(x-14, y-14, x+14, y+14,
                             fill="#0A1628", outline=col_cycle, width=2)
            self.create_text(x, y, text=label, fill=col_cycle,
                             font=("Consolas", 9, "bold"))

        # Flash
        if self._phase == 1:
            flash = abs(math.sin((t-70)*0.3))
            self.create_oval(cx-25, cy-25, cx+25, cy+25,
                             fill="", outline="#FFD700",
                             width=int(flash*4+1))

        # Products
        if self._phase == 2:
            appear = min(1.0, (t - 90) / 30)
            for i, label in enumerate(self._products):
                x = cx + 80 + i * 55
                y = cy + (i - len(self._products)//2) * 22
                col_cycle = ["#00FF9C","#00D4FF","#FFB300"][i % 3]
                self.create_oval(x-14, y-14, x+14, y+14,
                                 fill="#0A1628", outline=col_cycle,
                                 width=int(appear*2+1))
                self.create_text(x, y, text=label, fill=col_cycle,
                                 font=("Consolas", 9, "bold"))
