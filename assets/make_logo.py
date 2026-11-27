"""
Generate ChemLab logo PNG — gold circle bg, white icons (leaf, sun, gear).
Run once: python assets/make_logo.py
"""
import math
from PIL import Image, ImageDraw

SIZE   = 200
CX, CY = SIZE // 2, SIZE // 2

GOLD   = (201, 146, 42, 255)
WHITE  = (255, 255, 255, 255)
TRANS  = (0,   0,   0,   0)

img  = Image.new("RGBA", (SIZE, SIZE), TRANS)
draw = ImageDraw.Draw(img)

# ── Gold background circle ────────────────────────────────────────────────────
R = 95
draw.ellipse([CX-R, CY-R, CX+R, CY+R], fill=GOLD)

# ── Helper: draw a filled polygon from list of (x,y) ────────────────────────
def poly(pts, col=WHITE):
    draw.polygon(pts, fill=col)

def circle(cx, cy, r, col=WHITE):
    draw.ellipse([cx-r, cy-r, cx+r, cy+r], fill=col)

# ═══════════════════════════════════════════════════════════════════════════════
# 1. SUN / FLOWER  — top right area  (cx≈125, cy≈68)
# ═══════════════════════════════════════════════════════════════════════════════
scx, scy = 125, 68
sr_core  = 14   # core circle radius
sr_petal = 10   # petal size
num_pet  = 10   # number of rays

# Rays (elongated ovals around core)
for i in range(num_pet):
    angle = math.radians(i * (360 / num_pet))
    dist  = sr_core + sr_petal - 2
    px    = scx + dist * math.cos(angle)
    py    = scy + dist * math.sin(angle)
    # Draw petal as small circle
    circle(int(px), int(py), sr_petal - 3)

# Core circle (overwrites petal centres)
circle(scx, scy, sr_core)

# Centre hole
circle(scx, scy, sr_core - 7, GOLD)

# ═══════════════════════════════════════════════════════════════════════════════
# 2. LEAF  — left-centre area  (cx≈78, cy≈98)
# ═══════════════════════════════════════════════════════════════════════════════
lcx, lcy = 78, 100

# Leaf shape — two arcs meeting at tip and base
def leaf_shape(cx, cy, w, h, angle_deg):
    """Draw a leaf polygon rotated by angle_deg."""
    a = math.radians(angle_deg)
    pts = []
    # Build leaf in local coords then rotate
    n = 24
    # Top half of leaf (left curve)
    for i in range(n+1):
        t = i / n
        # Parametric leaf: x=sin(pi*t), y=t*2-1 scaled
        lx = w * math.sin(math.pi * t)
        ly = h * (t * 2 - 1)
        rx =  lx * math.cos(a) - ly * math.sin(a) + cx
        ry =  lx * math.sin(a) + ly * math.cos(a) + cy
        pts.append((rx, ry))
    # Bottom half (right curve, mirrored)
    for i in range(n, -1, -1):
        t = i / n
        lx = -w * 0.6 * math.sin(math.pi * t)
        ly = h * (t * 2 - 1)
        rx =  lx * math.cos(a) - ly * math.sin(a) + cx
        ry =  lx * math.sin(a) + ly * math.cos(a) + cy
        pts.append((rx, ry))
    if len(pts) >= 3:
        draw.polygon(pts, fill=WHITE)

leaf_shape(lcx, lcy, 18, 32, -30)

# Leaf midrib (thin line through centre)
a = math.radians(-30)
for i in range(-28, 28):
    px = lcx + i * math.sin(a + math.pi/2)
    py = lcy + i * math.cos(a + math.pi/2)
    # draw tiny gold dot on midrib to simulate vein
    draw.ellipse([px-1, py-1, px+1, py+1], fill=GOLD)

# ═══════════════════════════════════════════════════════════════════════════════
# 3. GEAR / SNOWFLAKE  — bottom-centre area  (cx≈118, cy≈142)
# ═══════════════════════════════════════════════════════════════════════════════
gcx, gcy = 118, 142
gr_core  = 13
gr_tooth = 7
num_teeth = 8

# Teeth
for i in range(num_teeth):
    angle = math.radians(i * (360 / num_teeth))
    dist  = gr_core + gr_tooth - 2
    tx    = gcx + dist * math.cos(angle)
    ty    = gcy + dist * math.sin(angle)
    # Tooth as small rounded rectangle approximated by circle
    circle(int(tx), int(ty), gr_tooth - 2)

# Core ring
circle(gcx, gcy, gr_core)
# Hole in centre
circle(gcx, gcy, gr_core - 7, GOLD)

# ═══════════════════════════════════════════════════════════════════════════════
# Save
# ═══════════════════════════════════════════════════════════════════════════════
import os
out = os.path.join(os.path.dirname(__file__), "logo.png")
img.save(out, "PNG")
print(f"Logo saved: {out}  ({SIZE}x{SIZE} px)")

# Also save a larger version for sidebar
img2 = img.resize((128, 128), Image.LANCZOS)
out2 = os.path.join(os.path.dirname(__file__), "logo_128.png")
img2.save(out2, "PNG")
print(f"Logo 128px saved: {out2}")

img3 = img.resize((48, 48), Image.LANCZOS)
out3 = os.path.join(os.path.dirname(__file__), "logo_48.png")
img3.save(out3, "PNG")
print(f"Logo 48px saved: {out3}")
