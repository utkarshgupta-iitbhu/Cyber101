"""Settings GUI tab for global application preferences."""
import customtkinter as ctk
from tkinter import filedialog, messagebox

from gui import theme
from gui.components.info_header import Info101Header
from core import config


class SettingsTab(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        
        self.current_config = config.load_config()

        # 1. 101 Educational Header
        self.info_header = Info101Header(
            self,
            tool_name="Settings & Authentication",
            concept="Stores global application preferences used by the toolkit.",
            why_use="Centralized settings keep export locations and appearance choices consistent across the application.",
            pro_tip="Keep exported reports in a folder with appropriate access permissions."
        )
        self.info_header.pack(fill="x", pady=(0, 15))

        # 2. Global Preferences Section
        self.pref_frame = ctk.CTkFrame(self, fg_color=theme.SURFACE_CARD, corner_radius=10)
        self.pref_frame.pack(fill="x", pady=(0, 15), padx=2)

        ctk.CTkLabel(self.pref_frame, text="⚙️ Global Preferences", font=ctk.CTkFont(family=theme.FONT_FAMILY, size=14, weight="bold"), text_color=theme.TEXT_PRIMARY).pack(anchor="w", padx=15, pady=(15, 5))

        self.export_frame = ctk.CTkFrame(self.pref_frame, fg_color="transparent")
        self.export_frame.pack(fill="x", padx=15, pady=(5, 15))
        self.export_frame.columnconfigure(1, weight=1)

        ctk.CTkLabel(self.export_frame, text="Default Export Directory:", font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12), text_color=theme.TEXT_SECONDARY).grid(row=0, column=0, sticky="w", pady=5)
        
        self.export_entry = ctk.CTkEntry(self.export_frame, font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12), text_color=theme.TEXT_SECONDARY)
        self.export_entry.grid(row=0, column=1, sticky="ew", padx=15, pady=5)
        self.export_entry.insert(0, self.current_config.get("export_directory", ""))

        self.browse_btn = ctk.CTkButton(self.export_frame, text="Browse", width=70, fg_color=theme.SURFACE_HOVER, hover_color=theme.SURFACE_ACTIVE, command=self.browse_directory)
        self.browse_btn.grid(row=0, column=2, pady=5)

        # 3. Save Button Area
        self.action_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.action_frame.pack(fill="x", pady=10, padx=2)

        self.save_btn = ctk.CTkButton(self.action_frame, text="Save Configuration", font=ctk.CTkFont(weight="bold"), fg_color=theme.ACCENT_CYAN_DIM, hover_color=theme.ACCENT_CYAN, command=self.save_settings)
        self.save_btn.pack(side="right")

    def browse_directory(self):
        folder = filedialog.askdirectory(title="Select Export Directory")
        if folder:
            self.export_entry.delete(0, "end")
            self.export_entry.insert(0, folder)

    def save_settings(self):
        new_config = {
            "export_directory": self.export_entry.get().strip(),
            "theme": "dark"
        }
        
        try:
            config.save_config(new_config)
            
            # Show temporary success state
            self.save_btn.configure(text="Saved Successfully!", fg_color=theme.ACCENT_GREEN, hover_color="#2ecc71")
            self.after(2000, lambda: self.save_btn.configure(text="Save Configuration", fg_color=theme.ACCENT_CYAN_DIM, hover_color=theme.ACCENT_CYAN))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save settings:\n{e}")