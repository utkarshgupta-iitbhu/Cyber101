"""
Professional IDE-grade Terminal Console Component.
"""
import customtkinter as ctk
from gui import theme


class CyberTerminal(ctk.CTkFrame):
    def __init__(self, parent, title: str = "Execution Console", **kwargs):
        super().__init__(
            parent,
            fg_color=theme.SURFACE_CARD,
            border_color=theme.BORDER_SUBTLE,
            border_width=1,
            corner_radius=10,
            **kwargs,
        )

        # --- Terminal Toolbar ---
        self.toolbar = ctk.CTkFrame(self, fg_color="transparent", height=36)
        self.toolbar.pack(fill="x", padx=14, pady=(10, 6))

        # Title & Status
        self.title_lbl = ctk.CTkLabel(
            self.toolbar,
            text=f"❯ {title}",
            font=ctk.CTkFont(family=theme.FONT_MONO, size=12, weight="bold"),
            text_color=theme.TEXT_SECONDARY,
        )
        self.title_lbl.pack(side="left")

        self.status_pill = ctk.CTkLabel(
            self.toolbar,
            text="● IDLE",
            font=ctk.CTkFont(family=theme.FONT_MONO, size=10, weight="bold"),
            text_color=theme.TEXT_MUTED,
            fg_color=theme.SURFACE_HOVER,
            corner_radius=4,
            width=65,
            height=20,
        )
        self.status_pill.pack(side="left", padx=12)

        # Toolbar Actions (Copy & Clear)
        self.clear_btn = ctk.CTkButton(
            self.toolbar,
            text="Clear",
            width=55,
            height=24,
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=11),
            fg_color=theme.SURFACE_HOVER,
            hover_color=theme.SURFACE_ACTIVE,
            text_color=theme.TEXT_SECONDARY,
            corner_radius=5,
            command=self.clear,
        )
        self.clear_btn.pack(side="right", padx=(6, 0))

        self.copy_btn = ctk.CTkButton(
            self.toolbar,
            text="Copy Logs",
            width=75,
            height=24,
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=11),
            fg_color=theme.SURFACE_HOVER,
            hover_color=theme.SURFACE_ACTIVE,
            text_color=theme.TEXT_SECONDARY,
            corner_radius=5,
            command=self.copy_logs,
        )
        self.copy_btn.pack(side="right")

        # --- Text Box Console ---
        self.textbox = ctk.CTkTextbox(
            self,
            font=ctk.CTkFont(family=theme.FONT_MONO, size=12),
            text_color="#E2E8F0",
            fg_color="#07090E",
            border_width=1,
            border_color="#182030",
            corner_radius=6,
            wrap="char",
        )
        self.textbox.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        self.textbox.configure(state="disabled")

    def write(self, text: str, stream_type: str = "stdout"):
        self.textbox.configure(state="normal")
        self.textbox.insert("end", text)
        self.textbox.configure(state="disabled")
        self.textbox.see("end")

    def set_status(self, status: str, color: str = theme.ACCENT_CYAN):
        self.status_pill.configure(text=f"● {status.upper()}", text_color=color)

    def clear(self):
        self.textbox.configure(state="normal")
        self.textbox.delete("1.0", "end")
        self.textbox.configure(state="disabled")
        self.set_status("IDLE", theme.TEXT_MUTED)

    def copy_logs(self):
        content = self.textbox.get("1.0", "end-1c")
        if content:
            self.clipboard_clear()
            self.clipboard_append(content)
            self.copy_btn.configure(text="Copied!", text_color=theme.ACCENT_GREEN)
            self.after(1500, lambda: self.copy_btn.configure(text="Copy Logs", text_color=theme.TEXT_SECONDARY))