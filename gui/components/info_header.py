"""
Modern Educational 101 Card with Collapsible Drawer (Collapsed by default).
"""
import customtkinter as ctk
from gui import theme


class Info101Header(ctk.CTkFrame):
    def __init__(
        self,
        parent,
        tool_name: str,
        concept: str,
        why_use: str,
        pro_tip: str = "",
        **kwargs,
    ):
        super().__init__(
            parent,
            fg_color=theme.SURFACE_CARD,
            border_color=theme.BORDER_SUBTLE,
            border_width=1,
            corner_radius=10,
            **kwargs,
        )

        self.is_collapsed = True  # <--- Set to True by default
        self.tool_name = tool_name
        self.concept = concept
        self.why_use = why_use
        self.pro_tip = pro_tip

        # --- Top Header Bar ---
        self.top_bar = ctk.CTkFrame(self, fg_color="transparent")
        self.top_bar.pack(fill="x", padx=16, pady=(12, 10))

        self.title_group = ctk.CTkFrame(self.top_bar, fg_color="transparent")
        self.title_group.pack(side="left")

        self.badge = ctk.CTkLabel(
            self.title_group,
            text="CYBER 101",
            font=ctk.CTkFont(family=theme.FONT_MONO, size=10, weight="bold"),
            text_color=theme.ACCENT_CYAN,
            fg_color="#083344",
            corner_radius=4,
            width=70,
            height=20,
        )
        self.badge.pack(side="left", padx=(0, 10))

        self.title_label = ctk.CTkLabel(
            self.title_group,
            text=f"Concepts & Workflow: {self.tool_name}",
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=14, weight="bold"),
            text_color=theme.TEXT_PRIMARY,
        )
        self.title_label.pack(side="left")

        # Collapse Button (Starts saying "Expand")
        self.toggle_btn = ctk.CTkButton(
            self.top_bar,
            text="▼ Expand",
            width=85,
            height=26,
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=11),
            fg_color=theme.SURFACE_HOVER,
            hover_color=theme.SURFACE_ACTIVE,
            text_color=theme.TEXT_SECONDARY,
            corner_radius=6,
            command=self.toggle_collapse,
        )
        self.toggle_btn.pack(side="right")

        # --- Expandable Body (Created but NOT packed initially) ---
        self.body_frame = ctk.CTkFrame(self, fg_color="transparent")
        
        self._add_bullet("What it does", self.concept, theme.TEXT_PRIMARY, theme.ACCENT_CYAN)
        self._add_bullet("Offensive / Defensive Context", self.why_use, theme.TEXT_SECONDARY, "#38BDF8")
        if self.pro_tip:
            self._add_bullet("Pro Tip", self.pro_tip, theme.ACCENT_GREEN, theme.ACCENT_GREEN)

    def _add_bullet(self, label: str, text: str, text_color: str, tag_color: str):
        row = ctk.CTkFrame(self.body_frame, fg_color="transparent")
        row.pack(fill="x", pady=2, anchor="w")

        tag = ctk.CTkLabel(
            row, text=f"▸ {label}:", font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12, weight="bold"), text_color=tag_color, width=170, anchor="w"
        )
        tag.pack(side="left", anchor="n")

        desc = ctk.CTkLabel(
            row, text=text, font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12), text_color=text_color, justify="left", wraplength=650, anchor="w"
        )
        desc.pack(side="left", fill="x", expand=True)

    def toggle_collapse(self):
        if self.is_collapsed:
            self.body_frame.pack(fill="x", padx=16, pady=(0, 14))
            self.toggle_btn.configure(text="▲ Collapse")
            self.is_collapsed = False
        else:
            self.body_frame.pack_forget()
            self.toggle_btn.configure(text="▼ Expand")
            self.is_collapsed = True