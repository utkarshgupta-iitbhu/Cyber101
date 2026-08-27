"""
Cyber 101 Toolkit - Design Tokens & Theme Configuration
"""

# Palette
BG_DARK = "#080A0F"          # Base canvas
SURFACE_CARD = "#111522"     # Elevated panels & tab cards
SURFACE_HOVER = "#181E30"    # Hover states
SURFACE_ACTIVE = "#1F2840"   # Active item highlight
BORDER_SUBTLE = "#1F293D"    # Clean subtle dividers

# Text Hierarchy
TEXT_PRIMARY = "#F8FAFC"     # Headers & crisp data (Slate 50)
TEXT_SECONDARY = "#94A3B8"   # Descriptions & body (Slate 400)
TEXT_MUTED = "#64748B"       # Category labels & placeholders (Slate 500)

# Accents & Semantics
ACCENT_CYAN = "#00E5FF"      # Brand electric cyan
ACCENT_CYAN_DIM = "#0284C7"  # Secondary cyan button
ACCENT_GREEN = "#10B981"     # Success / Connected
ACCENT_RED = "#F43F5E"       # Error / Alert / High Risk
ACCENT_AMBER = "#F59E0B"     # Warning / Medium Risk

# Typography Definitions
FONT_FAMILY = "Segoe UI" if True else "Helvetica"  # Native clean fallback
FONT_MONO = "Consolas"

def font_title():
    return (FONT_FAMILY, 18, "bold")

def font_subtitle():
    return (FONT_FAMILY, 14, "bold")

def font_body():
    return (FONT_FAMILY, 12, "normal")

def font_small():
    return (FONT_FAMILY, 11, "normal")

def font_mono():
    return (FONT_MONO, 12, "normal")

def font_mono_sm():
    return (FONT_MONO, 11, "normal")