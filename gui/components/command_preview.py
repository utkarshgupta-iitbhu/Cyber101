"""
Modern CLI Command Preview with One-Click Copy.
"""
import customtkinter as ctk
from gui import theme


class CommandPreviewBar(ctk.CTkFrame):
    def __init__(self, parent, initial_cmd: str = "", **kwargs):
        super().__init__(
            parent,
            fg_color=theme.SURFACE_CARD,
            border_color=theme.BORDER_SUBTLE,
            border_width=1,
            corner_radius=8,
            height=46,
            **kwargs,
        )
        self.pack_propagate(False)

        # Terminal prompt indicator '$'
        self.prompt_label = ctk.CTkLabel(
            self,
            text="$",
            font=ctk.CTkFont(family=theme.FONT_MONO, size=14, weight="bold"),
            text_color=theme.ACCENT_CYAN,
            width=28,
        )
        self.prompt_label.pack(side="left", padx=(10, 0))

        # Command text entry
        self.cmd_entry = ctk.CTkEntry(
            self,
            font=ctk.CTkFont(family=theme.FONT_MONO, size=12),
            text_color="#E2E8F0",
            fg_color="transparent",
            border_width=0,
        )
        self.cmd_entry.pack(side="left", fill="x", expand=True, padx=(4, 8))
        self.cmd_entry.insert(0, initial_cmd)
        self.cmd_entry.configure(state="readonly")

        # Copy Action Button
        self.copy_btn = ctk.CTkButton(
            self,
            text="Copy",
            width=60,
            height=26,
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=11, weight="bold"),
            fg_color=theme.SURFACE_HOVER,
            hover_color=theme.SURFACE_ACTIVE,
            text_color=theme.TEXT_PRIMARY,
            corner_radius=5,
            command=self.copy_to_clipboard,
        )
        self.copy_btn.pack(side="right", padx=(0, 10))

    def update_command(self, cmd_string: str):
        self.cmd_entry.configure(state="normal")
        self.cmd_entry.delete(0, "end")
        self.cmd_entry.insert(0, cmd_string)
        self.cmd_entry.configure(state="readonly")

    def copy_to_clipboard(self):
        cmd = self.cmd_entry.get()
        if cmd:
            self.clipboard_clear()
            self.clipboard_append(cmd)
            self.copy_btn.configure(text="Copied!", text_color=theme.ACCENT_GREEN)
            self.after(1500, lambda: self.copy_btn.configure(text="Copy", text_color=theme.TEXT_PRIMARY))