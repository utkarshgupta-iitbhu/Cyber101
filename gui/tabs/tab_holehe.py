"""
Holehe GUI Tab.
Identity OSINT: Checks whether an email address is registered on 120+ platforms.
"""
import customtkinter as ctk
import os
from pathlib import Path
import site
import shutil
import sys

from gui import theme
from gui.components.info_header import Info101Header
from gui.components.command_preview import CommandPreviewBar
from gui.components.terminal_output import CyberTerminal
from core.runner import AsyncCommandRunner
from core import config


class HoleheTab(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        
        self.runner = None

        # 1. Educational Header
        self.info_header = Info101Header(
            self,
            tool_name="Holehe (Email OSINT)",
            concept="Checks public account-recovery and signup responses across supported services to identify whether an email may be associated with an account.",
            why_use="Use it only for addresses and services you are authorized to assess. Results can be affected by rate limits, privacy settings, and service changes.",
            pro_tip="Enable 'Show Only Registered Accounts' to focus the output, and respect each service's terms and rate limits."
        )
        self.info_header.pack(fill="x", pady=(0, 15))

        # 2. Control Panel
        self.controls = ctk.CTkFrame(self, fg_color=theme.SURFACE_CARD, corner_radius=10)
        self.controls.pack(fill="x", pady=(0, 15), padx=2)

        # Row 0: Target Email
        ctk.CTkLabel(
            self.controls, 
            text="Target Email:", 
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12, weight="bold"), 
            text_color=theme.TEXT_PRIMARY
        ).grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")
        
        self.email_entry = ctk.CTkEntry(
            self.controls, 
            width=320, 
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12), 
            placeholder_text="target@example.com"
        )
        self.email_entry.grid(row=0, column=1, padx=(0, 15), pady=(15, 5), sticky="ew")
        self.email_entry.bind("<Return>", lambda event: self.start_scan())

        # Row 1: Options
        self.options_frame = ctk.CTkFrame(self.controls, fg_color="transparent")
        self.options_frame.grid(row=1, column=1, padx=(0, 15), pady=5, sticky="ew")
        
        self.only_used_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            self.options_frame, 
            text="Show Only Registered Accounts (--only-used)", 
            variable=self.only_used_var, 
            text_color=theme.TEXT_SECONDARY,
            command=self.update_preview
        ).pack(side="left", padx=(0, 15))

        self.export_csv_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            self.options_frame, 
            text="Export to CSV (--csv)", 
            variable=self.export_csv_var, 
            text_color=theme.ACCENT_CYAN, 
            command=self.update_preview
        ).pack(side="left")

        # Row 2: Action Buttons
        self.action_frame = ctk.CTkFrame(self.controls, fg_color="transparent")
        self.action_frame.grid(row=2, column=0, columnspan=3, padx=15, pady=(5, 15), sticky="e")

        self.stop_btn = ctk.CTkButton(
            self.action_frame, 
            text="Stop Scan", 
            width=100, 
            font=ctk.CTkFont(weight="bold"), 
            fg_color=theme.ACCENT_RED, 
            hover_color="#E11D48", 
            command=self.stop_scan
        )
        self.stop_btn.pack(side="left", padx=(0, 10))
        self.stop_btn.configure(state="disabled")

        self.run_btn = ctk.CTkButton(
            self.action_frame, 
            text="Check Email", 
            width=120, 
            font=ctk.CTkFont(weight="bold"), 
            fg_color=theme.ACCENT_CYAN_DIM, 
            hover_color=theme.ACCENT_CYAN, 
            command=self.start_scan
        )
        self.run_btn.pack(side="left")

        self.controls.columnconfigure(1, weight=1)

        # 3. CLI Command Preview
        self.cmd_preview = CommandPreviewBar(self, initial_cmd="python -m holehe target@example.com --only-used --no-color")
        self.cmd_preview.pack(fill="x", pady=(0, 15), padx=2)
        
        self.email_entry.bind("<KeyRelease>", self.update_preview)

        # 4. Terminal Output
        self.terminal = CyberTerminal(self, title="Holehe Output Stream")
        self.terminal.pack(fill="both", expand=True, padx=2, pady=(0, 2))

    def update_preview(self, event=None):
        email = self.email_entry.get().strip() or "target@example.com"
        
        cmd = f"holehe {email} --no-color"
        if self.only_used_var.get():
            cmd += " --only-used"
        if self.export_csv_var.get():
            cmd += " --csv"
            
        self.cmd_preview.update_command(cmd)

    def start_scan(self):
        email = self.email_entry.get().strip()
        if not email or "@" not in email:
            self.terminal.write("[!] Error: Please enter a valid email address.\n", "stderr")
            return

        # Prepare export directory
        current_config = config.load_config()
        export_dir = current_config.get("export_directory", "exports")
        if not os.path.exists(export_dir):
            os.makedirs(export_dir, exist_ok=True)

        holehe_command = shutil.which("holehe")
        user_holehe = Path(site.getusersitepackages()).parent / "Scripts" / "holehe.exe"
        if not holehe_command and user_holehe.is_file():
            holehe_command = str(user_holehe)
        if holehe_command:
            cmd = [holehe_command, email, "--no-color", "--no-clear"]
        else:
            cmd = [
                sys.executable,
                "-X",
                "utf8",
                "-c",
                "from holehe.core import main; main()",
                email,
                "--no-color",
                "--no-clear",
            ]
        
        if self.only_used_var.get():
            cmd.append("--only-used")
            
        if self.export_csv_var.get():
            cmd.append("--csv")
            
        # UI State Updates
        self.run_btn.configure(state="disabled", text="Checking...")
        self.stop_btn.configure(state="normal")
        self.terminal.clear()
        self.terminal.set_status("RUNNING", theme.ACCENT_AMBER)

        # Launch background runner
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
        self.run_btn.configure(state="normal", text="Check Email")
        self.stop_btn.configure(state="disabled")
        
        if return_code == 0:
            self.terminal.set_status("FINISHED", theme.ACCENT_GREEN)
            if self.export_csv_var.get():
                export_dir = config.load_config().get("export_directory", "exports")
                self.terminal.write(f"\n[+] CSV Report generated in export directory: {export_dir}\n")
        else:
            self.terminal.set_status("ABORTED", theme.ACCENT_RED)