"""
h8mail Email Breach & OSINT GUI Tab.
Queries remote services and local breach dumps to locate compromised credentials.
"""
import customtkinter as ctk
from tkinter import filedialog
import os

from gui import theme
from gui.components.info_header import Info101Header
from gui.components.command_preview import CommandPreviewBar
from gui.components.terminal_output import CyberTerminal
from core.runner import AsyncCommandRunner


class H8mailTab(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.runner = None

        # 1. Educational Header
        self.info_header = Info101Header(
            self,
            tool_name="h8mail Breach Hunter",
            concept="Cross-references email addresses against public breach endpoints and local cleartext/compressed credential dumps.",
            why_use="Use it to assess exposure for accounts you own or are authorized to investigate, while handling breach data as sensitive material.",
            pro_tip="Prefer a single approved address or target list, and keep local breach dumps access-controlled."
        )
        self.info_header.pack(fill="x", pady=(0, 15))

        # 2. Control Panel
        self.controls = ctk.CTkFrame(self, fg_color=theme.SURFACE_CARD, corner_radius=10)
        self.controls.pack(fill="x", pady=(0, 15), padx=2)

        # Row 0: Target Email / Target File
        ctk.CTkLabel(
            self.controls,
            text="Target:",
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12, weight="bold"),
            text_color=theme.TEXT_PRIMARY,
        ).grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")

        self.target_entry = ctk.CTkEntry(
            self.controls,
            width=360,
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12),
            text_color=theme.TEXT_SECONDARY,
            placeholder_text="user@example.com OR path/to/targets.txt",
        )
        self.target_entry.grid(row=0, column=1, padx=(0, 10), pady=(15, 5), sticky="ew")

        self.browse_target_btn = ctk.CTkButton(
            self.controls,
            text="Browse List",
            width=100,
            fg_color=theme.SURFACE_HOVER,
            hover_color=theme.SURFACE_ACTIVE,
            command=self.browse_targets_file,
        )
        self.browse_target_btn.grid(row=0, column=2, padx=(0, 15), pady=(15, 5))

        # Row 1: Local Breach Source (-lb)
        ctk.CTkLabel(
            self.controls,
            text="Local Dump (Optional):",
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12, weight="bold"),
            text_color=theme.TEXT_PRIMARY,
        ).grid(row=1, column=0, padx=15, pady=5, sticky="w")

        self.dump_entry = ctk.CTkEntry(
            self.controls,
            width=360,
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12),
            text_color=theme.TEXT_SECONDARY,
            placeholder_text="Path to local folder, .txt, or .gz breach file",
        )
        self.dump_entry.grid(row=1, column=1, padx=(0, 10), pady=5, sticky="ew")

        self.browse_dump_btn = ctk.CTkButton(
            self.controls,
            text="Browse Dump",
            width=100,
            fg_color=theme.SURFACE_HOVER,
            hover_color=theme.SURFACE_ACTIVE,
            command=self.browse_dump_source,
        )
        self.browse_dump_btn.grid(row=1, column=2, padx=(0, 15), pady=5)

        # Row 2: Action Buttons
        self.action_frame = ctk.CTkFrame(self.controls, fg_color="transparent")
        self.action_frame.grid(row=2, column=0, columnspan=3, padx=15, pady=(10, 15), sticky="e")

        self.stop_btn = ctk.CTkButton(
            self.action_frame,
            text="Stop Search",
            width=100,
            font=ctk.CTkFont(weight="bold"),
            fg_color=theme.ACCENT_RED,
            hover_color="#E11D48",
            command=self.stop_search,
        )
        self.stop_btn.pack(side="left", padx=(0, 10))
        self.stop_btn.configure(state="disabled")

        self.run_btn = ctk.CTkButton(
            self.action_frame,
            text="Hunt Breaches",
            width=120,
            font=ctk.CTkFont(weight="bold"),
            fg_color=theme.ACCENT_CYAN_DIM,
            hover_color=theme.ACCENT_CYAN,
            command=self.start_search,
        )
        self.run_btn.pack(side="left")

        self.controls.columnconfigure(1, weight=1)

        # 3. CLI Command Preview
        self.cmd_preview = CommandPreviewBar(self, initial_cmd="python -m h8mail -t <target>")
        self.cmd_preview.pack(fill="x", pady=(0, 15), padx=2)

        self.target_entry.bind("<KeyRelease>", self.update_preview)
        self.dump_entry.bind("<KeyRelease>", self.update_preview)
        self.target_entry.bind("<Return>", lambda _event: self.start_search())

        # 4. Terminal Output
        self.terminal = CyberTerminal(self, title="h8mail Breach Stream")
        self.terminal.pack(fill="both", expand=True, padx=2, pady=(0, 2))

    def browse_targets_file(self):
        file_path = filedialog.askopenfilename(
            title="Select Target File",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        if file_path:
            self.target_entry.delete(0, "end")
            self.target_entry.insert(0, file_path)
            self.update_preview()

    def browse_dump_source(self):
        path = filedialog.askopenfilename(
            title="Select Breach Dump File",
            filetypes=[("Text/Gzip Files", "*.txt *.gz *.tar.gz"), ("All Files", "*.*")]
        )
        if not path:
            path = filedialog.askdirectory(title="Or Select Breach Directory")
        if path:
            self.dump_entry.delete(0, "end")
            self.dump_entry.insert(0, path)
            self.update_preview()

    def update_preview(self, event=None):
        target = self.target_entry.get().strip() or "<target>"
        dump = self.dump_entry.get().strip()

        cmd = f"python -m h8mail -t \"{target}\""
        if dump:
            cmd += f" -lb \"{dump}\""

        self.cmd_preview.update_command(cmd)

    def start_search(self):
        target = self.target_entry.get().strip()
        if not target:
            self.terminal.clear()
            self.terminal.write("[!] Error: Please provide an email address or target file path.\n", "stderr")
            return

        dump = self.dump_entry.get().strip()

        cmd = ["python", "-m", "h8mail", "-t", target]
        if dump:
            if os.path.exists(dump):
                cmd.extend(["-lb", dump])
            else:
                self.terminal.clear()
                self.terminal.write(f"[!] Warning: Local dump path does not exist: {dump}\n", "stderr")
                return

        # UI State Updates
        self.run_btn.configure(state="disabled", text="Hunting...")
        self.stop_btn.configure(state="normal")
        self.target_entry.configure(state="disabled")
        self.dump_entry.configure(state="disabled")
        self.browse_target_btn.configure(state="disabled")
        self.browse_dump_btn.configure(state="disabled")
        self.terminal.clear()
        self.terminal.set_status("SEARCHING", theme.ACCENT_AMBER)

        self.runner = AsyncCommandRunner(
            command=cmd,
            on_output=lambda text, stream: self.after(0, self.terminal.write, text, stream),
            on_complete=lambda code: self.after(0, self.on_search_complete, code),
        )
        self.runner.start()

    def stop_search(self):
        if self.runner and self.runner.is_running:
            self.runner.stop()

    def on_search_complete(self, return_code):
        self.run_btn.configure(state="normal", text="Hunt Breaches")
        self.stop_btn.configure(state="disabled")
        self.target_entry.configure(state="normal")
        self.dump_entry.configure(state="normal")
        self.browse_target_btn.configure(state="normal")
        self.browse_dump_btn.configure(state="normal")

        if return_code == 0:
            self.terminal.set_status("FINISHED", theme.ACCENT_GREEN)
        else:
            self.terminal.set_status("STOPPED", theme.ACCENT_RED)