"""
ExifTool GUI Tab - Extracts metadata from files.
"""
import customtkinter as ctk
from tkinter import filedialog
import os

from gui import theme
from gui.components.info_header import Info101Header
from gui.components.command_preview import CommandPreviewBar
from gui.components.terminal_output import CyberTerminal
from core.runner import AsyncCommandRunner
from core.paths import get_bin_path


class ExifToolTab(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        
        # 1. 101 Educational Header
        self.info_header = Info101Header(
            self,
            tool_name="ExifTool",
            concept="Extracts hidden metadata (EXIF data) embedded inside files like images, PDFs, and documents.",
            why_use="Use it for authorized digital forensics, privacy review, and incident response to identify metadata that a file may disclose.",
            pro_tip="Review GPS, author, software, and creation-time fields before sharing files publicly."
        )
        self.info_header.pack(fill="x", pady=(0, 15))

        # 2. Control Panel (Inputs)
        self.controls = ctk.CTkFrame(self, fg_color=theme.SURFACE_CARD, corner_radius=8)
        self.controls.pack(fill="x", pady=(0, 15), padx=2)

        self.file_lbl = ctk.CTkLabel(
            self.controls, text="Target File:", font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12, weight="bold"), text_color=theme.TEXT_PRIMARY
        )
        self.file_lbl.grid(row=0, column=0, padx=15, pady=15, sticky="w")

        self.file_entry = ctk.CTkEntry(
            self.controls, width=350, font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12), text_color=theme.TEXT_SECONDARY
        )
        self.file_entry.grid(row=0, column=1, padx=(0, 10), pady=15, sticky="ew")
        self.file_entry.bind("<Return>", lambda _event: self.run_tool())
        
        self.browse_btn = ctk.CTkButton(
            self.controls, text="Browse", width=80, fg_color=theme.SURFACE_HOVER, hover_color=theme.SURFACE_ACTIVE, command=self.browse_file
        )
        self.browse_btn.grid(row=0, column=2, padx=(0, 15), pady=15)

        self.run_btn = ctk.CTkButton(
            self.controls, text="Extract Metadata", font=ctk.CTkFont(weight="bold"), fg_color=theme.ACCENT_CYAN_DIM, hover_color=theme.ACCENT_CYAN, command=self.run_tool
        )
        self.run_btn.grid(row=0, column=3, padx=(10, 15), pady=15)

        self.controls.columnconfigure(1, weight=1) # Make the entry box expand

        # 3. Command Preview Bar
        self.cmd_preview = CommandPreviewBar(self, initial_cmd="exiftool <file>")
        self.cmd_preview.pack(fill="x", pady=(0, 15), padx=2)

        # 4. Terminal Output
        self.terminal = CyberTerminal(self, title="ExifTool Output")
        self.terminal.pack(fill="both", expand=True, padx=2, pady=(0, 2))

        self.runner = None

    def browse_file(self):
        """Opens a file dialog to select a target."""
        filepath = filedialog.askopenfilename(title="Select File for ExifTool")
        if filepath:
            self.file_entry.delete(0, "end")
            self.file_entry.insert(0, filepath)
            
            # Update the CLI preview to show what we are about to run
            # We put quotes around the filepath in case it has spaces
            self.cmd_preview.update_command(f'exiftool "{filepath}"')

    def run_tool(self):
        """Executes the tool in a background thread."""
        target = self.file_entry.get().strip()
        if not target or not os.path.exists(target):
            self.terminal.write("[!] Please select a valid file first.\n", "stderr")
            return

        # Prepare UI for running state
        self.run_btn.configure(state="disabled", text="Running...")
        self.terminal.clear()
        self.terminal.set_status("RUNNING", theme.ACCENT_AMBER)

        # Get the binary path using our core path resolver
        binary_path = get_bin_path("exiftool")
        command = [binary_path, target]

        self.runner = AsyncCommandRunner(
            command=command,
            on_output=lambda text, stream: self.after(0, self.terminal.write, text, stream),
            on_complete=lambda code: self.after(0, self.on_complete, code),
        )
        self.runner.start()

    def on_complete(self, return_code: int):
        """Callback when the background process finishes."""
        self.run_btn.configure(state="normal", text="Extract Metadata")
        
        if return_code == 0:
            self.terminal.set_status("FINISHED", theme.ACCENT_GREEN)
        else:
            self.terminal.set_status("ERROR", theme.ACCENT_RED)
            self.terminal.write(f"\n[!] Process exited with code {return_code}. Is exiftool in the bin/ folder?\n", "stderr")