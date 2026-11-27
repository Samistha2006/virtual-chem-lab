"""
ChemLab UI Theme — Chanakya University Official
Exact match: chanakyauniversity.edu.in
WHITE background + NAVY BLUE titles + GOLD accents
"""

# ── Official Chanakya University Colours ──────────────────────────────────────
CU_NAVY       = "#0D1B4B"   # deep navy — headings and primary blue
CU_NAVY_MID   = "#1A2B6B"   # medium navy — hover states
CU_NAVY_LIGHT = "#243580"   # lighter navy — subtle accents
CU_GOLD       = "#C9922A"   # warm gold accent
CU_GOLD_LIGHT = "#E0B040"   # lighter gold — highlights
CU_GOLD_PALE  = "#F0CC70"   # pale gold
CU_GOLD_DARK  = "#8A5D13"   # readable gold text on light backgrounds
CU_WHITE      = "#FFFFFF"   # pure white
CU_OFF_WHITE  = "#EEF5FF"   # pale blue text/background
CU_LIGHT_BG   = "#BFD5F5"   # light blue section background
CU_GREY       = "#4B5563"   # readable body text on light backgrounds
CU_LIGHT_GREY = "#C5D8F7"   # pale blue text on dark backgrounds
CU_BORDER     = "#5C83C7"   # blue block border

# ── Semantic mappings ─────────────────────────────────────────────────────────
# Main window and content areas — WHITE
BG_DARK       = CU_WHITE       # white page background
BG_SIDEBAR    = CU_NAVY        # sidebar — deep navy
BG_CARD       = CU_NAVY        # dashboard-style blue panels
BG_CARD2      = CU_NAVY_MID    # secondary blue panels
BG_INPUT      = CU_WHITE       # white inputs
BG_HOVER      = CU_NAVY_LIGHT  # blue hover background

ACCENT        = CU_GOLD_LIGHT
ACCENT2       = CU_GOLD_PALE
ACCENT_GREEN  = "#2E7D32"
ACCENT_RED    = "#C62828"
ACCENT_YELLOW = CU_GOLD_LIGHT
ACCENT_PURPLE = "#6A1B9A"
ACCENT_TEAL   = "#00695C"
ACCENT_TEAL2  = "#00695C"

GLOW_CYAN     = CU_GOLD_LIGHT
GLOW_GREEN    = "#2E7D32"
GLOW_AMBER    = CU_GOLD
GLASS_BG      = CU_OFF_WHITE

TEXT_PRIMARY   = CU_WHITE      # white — text on blue panels
TEXT_SECONDARY = CU_OFF_WHITE  # pale blue — secondary text on blue panels
TEXT_ACCENT    = CU_GOLD_DARK  # accessible gold accent text
TEXT_INPUT     = CU_NAVY       # dark text on white input fields

BORDER        = CU_BORDER
BORDER_ACCENT = CU_GOLD

# Shorthand aliases used across all modules
MAROON        = CU_NAVY
MAROON_LIGHT  = CU_NAVY_MID
MAROON_DEEP   = CU_NAVY
GOLD          = CU_GOLD
GOLD_LIGHT    = CU_GOLD_LIGHT
GOLD_DEEP     = CU_GOLD_DARK
CREAM         = CU_OFF_WHITE
CREAM_DIM     = CU_LIGHT_GREY

# ── Fonts ─────────────────────────────────────────────────────────────────────
FONT_FAMILY  = "Segoe UI"
FONT_MONO    = "Consolas"

FONT_H1      = (FONT_FAMILY, 26, "bold")
FONT_H2      = (FONT_FAMILY, 18, "bold")
FONT_H3      = (FONT_FAMILY, 13, "bold")
FONT_BODY    = (FONT_FAMILY, 11)
FONT_SMALL   = (FONT_FAMILY, 9)
FONT_MONO_SM = (FONT_MONO,   10)
FONT_MONO_MD = (FONT_MONO,   12)

# ── Sizes ─────────────────────────────────────────────────────────────────────
SIDEBAR_W = 236
HEADER_H  = 68
PAD       = 16
PAD_SM    = 8
CORNER    = 8

# ── Style dicts (NO font/height/width) ────────────────────────────────────────
BTN_PRIMARY = {
    "fg_color":      CU_GOLD,
    "hover_color":   CU_GOLD_LIGHT,
    "text_color":    CU_NAVY,
    "corner_radius": 6,
}

BTN_SECONDARY = {
    "fg_color":      CU_NAVY,
    "hover_color":   CU_NAVY_MID,
    "text_color":    CU_WHITE,
    "border_color":  CU_GOLD_LIGHT,
    "border_width":  1,
    "corner_radius": 6,
}

BTN_DANGER = {
    "fg_color":      "#C62828",
    "hover_color":   "#B71C1C",
    "text_color":    CU_WHITE,
    "corner_radius": 6,
}

BTN_SUCCESS = {
    "fg_color":      "#2E7D32",
    "hover_color":   "#1B5E20",
    "text_color":    CU_WHITE,
    "corner_radius": 6,
}

ENTRY_STYLE = {
    "fg_color":      CU_WHITE,
    "text_color":    TEXT_INPUT,
    "border_color":  CU_GOLD_LIGHT,
    "border_width":  1,
    "corner_radius": 6,
}

FRAME_CARD = {
    "fg_color":      CU_WHITE,
    "corner_radius": CORNER,
    "border_color":  CU_BORDER,
    "border_width":  1,
}
