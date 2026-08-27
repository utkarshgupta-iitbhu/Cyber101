"""
Maigret GUI Tab.
Identity OSINT: Hunts down a target username across thousands of websites.
"""
import customtkinter as ctk
import os
import threading
from core import config

from gui import theme
from gui.components.info_header import Info101Header
from gui.components.command_preview import CommandPreviewBar
from gui.components.terminal_output import CyberTerminal
from core.runner import AsyncCommandRunner


class MaigretTab(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        
        self.runner = None

        # 1. Educational Header
        self.info_header = Info101Header(
            self,
            tool_name="Maigret (Username OSINT)",
            concept="Collects a dossier on a person by searching for their username across 3000+ websites, forums, and social media platforms.",
            why_use="Use it to review publicly visible username reuse during an authorized investigation. A matching handle does not prove the accounts belong to the same person.",
            pro_tip="Prefer distinctive handles, treat matches as leads, and verify findings from the source site before drawing conclusions."
        )
        self.info_header.pack(fill="x", pady=(0, 15))

        # 2. Control Panel
        self.controls = ctk.CTkFrame(self, fg_color=theme.SURFACE_CARD, corner_radius=10)
        self.controls.pack(fill="x", pady=(0, 15), padx=2)

        # Row 0: Target Username
        ctk.CTkLabel(self.controls, text="Target Username:", font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12, weight="bold"), text_color=theme.TEXT_PRIMARY).grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")
        
        self.user_entry = ctk.CTkEntry(self.controls, width=300, font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12), placeholder_text="e.g., target_handle_123")
        self.user_entry.grid(row=0, column=1, padx=(0, 15), pady=(15, 5), sticky="ew")
        self.user_entry.bind("<Return>", lambda event: self.start_scan())

        # Row 1: Scan Mode
        self.mode_frame = ctk.CTkFrame(self.controls, fg_color="transparent")
        self.mode_frame.grid(row=1, column=1, padx=(0, 15), pady=5, sticky="ew")
        
        self.scan_mode = ctk.StringVar(value="top")
        ctk.CTkRadioButton(self.mode_frame, text="Top Sites (Fast)", variable=self.scan_mode, value="top", text_color=theme.TEXT_SECONDARY, command=self.update_preview).pack(side="left", padx=(0, 15))
        ctk.CTkRadioButton(self.mode_frame, text="All Sites (Slow & Deep)", variable=self.scan_mode, value="all", text_color=theme.TEXT_SECONDARY, command=self.update_preview).pack(side="left")

        # HTML Report Checkbox
        self.html_report = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(self.mode_frame, text="Generate HTML Report", variable=self.html_report, text_color=theme.ACCENT_CYAN, command=self.update_preview).pack(side="right")

        # Row 2: Actions
        self.action_frame = ctk.CTkFrame(self.controls, fg_color="transparent")
        self.action_frame.grid(row=2, column=0, columnspan=3, padx=15, pady=(5, 15), sticky="e")

        self.stop_btn = ctk.CTkButton(self.action_frame, text="Stop Scan", width=100, font=ctk.CTkFont(weight="bold"), fg_color=theme.ACCENT_RED, hover_color="#E11D48", command=self.stop_scan)
        self.stop_btn.pack(side="left", padx=(0, 10))
        self.stop_btn.configure(state="disabled")

        self.run_btn = ctk.CTkButton(self.action_frame, text="Hunt Username", width=120, font=ctk.CTkFont(weight="bold"), fg_color=theme.ACCENT_CYAN_DIM, hover_color=theme.ACCENT_CYAN, command=self.start_scan)
        self.run_btn.pack(side="left")

        self.controls.columnconfigure(1, weight=1)

        # 3. CLI Command Preview
        self.cmd_preview = CommandPreviewBar(self, initial_cmd="maigret target_handle_123 --top-sites --html")
        self.cmd_preview.pack(fill="x", pady=(0, 15), padx=2)
        
        self.user_entry.bind("<KeyRelease>", self.update_preview)

        # 4. Terminal Output
        self.terminal = CyberTerminal(self, title="Maigret Output Stream")
        self.terminal.pack(fill="both", expand=True, padx=2, pady=(0, 2))

    def update_preview(self, event=None):
        user = self.user_entry.get().strip() or "target_handle_123"
        mode_flag = "--top-sites 500" if self.scan_mode.get() == "top" else "-a"
        
        cmd = f"maigret {user} {mode_flag}"
        if self.html_report.get():
            cmd += " --html"
            
        self.cmd_preview.update_command(cmd)

    def start_scan(self):
        user = self.user_entry.get().strip()
        if not user:
            self.terminal.write("[!] Error: You must enter a target username.\n", "stderr")
            return

        # Fetch the export directory from global settings
        current_config = config.load_config()
        export_dir = current_config.get("export_directory", "exports")
        
        # Ensure the export folder actually exists before running
        if not os.path.exists(export_dir):
            os.makedirs(export_dir)

        # Build command array safely with UTF-8 encoding
        cmd = ["python", "-X", "utf8", "-m", "maigret", user, "--no-color"]
        
        if self.scan_mode.get() == "top":
            cmd.extend(["--top-sites", "500"])
        else:
            cmd.append("-a")
        
        if self.html_report.get():
            cmd.append("--html")
            # Force Maigret to drop the report into our sandboxed folder
            cmd.extend(["--folderoutput", export_dir])
            
        # UI State Updates
        self.run_btn.configure(state="disabled", text="Hunting...")
        self.stop_btn.configure(state="normal")
        self.terminal.clear()
        self.terminal.set_status("RUNNING", theme.ACCENT_AMBER)

        # Launch the Async Runner
        self.runner = AsyncCommandRunner(
            command=cmd,
            on_output=lambda text, stream: self.after(0, self.terminal.write, text, stream),
            on_complete=lambda code: self.after(0, self.on_scan_complete, code),
        )
        self.runner.start()

    def stop_scan(self):
        if self.runner and self.runner.is_running:
            self.runner.stop()

    def on_scan_complete(self, return_code):
        self.run_btn.configure(state="normal", text="Hunt Username")
        self.stop_btn.configure(state="disabled")
        
        if return_code == 0:
            self.terminal.set_status("FINISHED", theme.ACCENT_GREEN)
            if self.html_report.get():
                export_dir = config.load_config().get("export_directory", "exports")
                self.terminal.write(f"\n[+] HTML Report securely saved to: {export_dir}\n")
        else:
            self.terminal.set_status("ABORTED", theme.ACCENT_RED)