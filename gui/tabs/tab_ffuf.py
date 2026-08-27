"""
FFUF (Fast Web Fuzzer) GUI Tab.
Handles directory and file brute-forcing using wordlists.
"""
import customtkinter as ctk
from tkinter import filedialog
import os

from gui import theme
from gui.components.info_header import Info101Header
from gui.components.command_preview import CommandPreviewBar
from gui.components.terminal_output import CyberTerminal
from core.runner import AsyncCommandRunner
from core.paths import get_bin_path, get_wordlist_path


class FFUFTab(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        
        self.runner = None

        # 1. Educational Header
        self.info_header = Info101Header(
            self,
            tool_name="FFUF (Web Fuzzer)",
            concept="Automates the discovery of hidden directories, administrative panels, and sensitive files by rapidly throwing thousands of words from a dictionary (wordlist) at a web server.",
            why_use="Use it during an authorized assessment to identify unintentionally exposed paths and files that are not linked from a site.",
            pro_tip="Place the 'FUZZ' keyword exactly where the wordlist should be injected, and start with a small approved wordlist to avoid unnecessary traffic."
        )
        self.info_header.pack(fill="x", pady=(0, 15))

        # 2. Control Panel
        self.controls = ctk.CTkFrame(self, fg_color=theme.SURFACE_CARD, corner_radius=10)
        self.controls.pack(fill="x", pady=(0, 15), padx=2)

        # Row 0: Target URL
        ctk.CTkLabel(self.controls, text="Target URL:", font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12, weight="bold"), text_color=theme.TEXT_PRIMARY).grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")
        self.url_entry = ctk.CTkEntry(self.controls, width=350, font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12), placeholder_text="https://example.com/FUZZ")
        self.url_entry.grid(row=0, column=1, columnspan=2, padx=(0, 15), pady=(15, 5), sticky="ew")
        self.url_entry.bind("<Return>", lambda _event: self.start_scan())

        # Row 1: Wordlist
        ctk.CTkLabel(self.controls, text="Wordlist:", font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12, weight="bold"), text_color=theme.TEXT_PRIMARY).grid(row=1, column=0, padx=15, pady=5, sticky="w")
        self.wordlist_entry = ctk.CTkEntry(self.controls, font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12), text_color=theme.TEXT_SECONDARY)
        self.wordlist_entry.grid(row=1, column=1, padx=(0, 10), pady=5, sticky="ew")
        
        # Pre-fill with our default commons wordlist if it exists
        default_wordlist = get_wordlist_path("commons.txt")
        if os.path.exists(default_wordlist):
            self.wordlist_entry.insert(0, default_wordlist)
            
        ctk.CTkButton(self.controls, text="Browse", width=70, fg_color=theme.SURFACE_HOVER, hover_color=theme.SURFACE_ACTIVE, command=self.browse_wordlist).grid(row=1, column=2, padx=(0, 15), pady=5)

        # Row 2: Filters & Extensions
        self.filter_frame = ctk.CTkFrame(self.controls, fg_color="transparent")
        self.filter_frame.grid(row=2, column=1, columnspan=2, padx=(0, 15), pady=5, sticky="ew")
        
        ctk.CTkLabel(self.filter_frame, text="Filter Codes (-fc):", font=ctk.CTkFont(family=theme.FONT_FAMILY, size=11), text_color=theme.TEXT_MUTED).pack(side="left")
        self.fc_entry = ctk.CTkEntry(self.filter_frame, width=80, font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12))
        self.fc_entry.pack(side="left", padx=(5, 15))
        self.fc_entry.insert(0, "404")  # Default to hiding 404 Not Found errors
        
        ctk.CTkLabel(self.filter_frame, text="Extensions (-e):", font=ctk.CTkFont(family=theme.FONT_FAMILY, size=11), text_color=theme.TEXT_MUTED).pack(side="left")
        self.ext_entry = ctk.CTkEntry(self.filter_frame, width=120, font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12), placeholder_text=".php,.txt,.zip")
        self.ext_entry.pack(side="left", padx=(5, 0))

        # Row 3: Actions
        self.action_frame = ctk.CTkFrame(self.controls, fg_color="transparent")
        self.action_frame.grid(row=3, column=0, columnspan=3, padx=15, pady=(5, 15), sticky="e")

        self.stop_btn = ctk.CTkButton(self.action_frame, text="Stop Scan", width=100, font=ctk.CTkFont(weight="bold"), fg_color=theme.ACCENT_RED, hover_color="#E11D48", command=self.stop_scan)
        self.stop_btn.pack(side="left", padx=(0, 10))
        self.stop_btn.configure(state="disabled")

        self.run_btn = ctk.CTkButton(self.action_frame, text="Launch Fuzzer", width=120, font=ctk.CTkFont(weight="bold"), fg_color=theme.ACCENT_CYAN_DIM, hover_color=theme.ACCENT_CYAN, command=self.start_scan)
        self.run_btn.pack(side="left")

        self.controls.columnconfigure(1, weight=1)

        # 3. CLI Command Preview
        self.cmd_preview = CommandPreviewBar(self, initial_cmd="ffuf -u https://target.com/FUZZ -w wordlist.txt -fc 404")
        self.cmd_preview.pack(fill="x", pady=(0, 15), padx=2)
        
        # Real-time preview updating
        self.url_entry.bind("<KeyRelease>", self.update_preview)
        self.wordlist_entry.bind("<KeyRelease>", self.update_preview)
        self.fc_entry.bind("<KeyRelease>", self.update_preview)
        self.ext_entry.bind("<KeyRelease>", self.update_preview)

        # 4. Terminal Output
        self.terminal = CyberTerminal(self, title="FFUF Output Stream")
        self.terminal.pack(fill="both", expand=True, padx=2, pady=(0, 2))

    def browse_wordlist(self):
        filepath = filedialog.askopenfilename(title="Select Wordlist", filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")])
        if filepath:
            self.wordlist_entry.delete(0, "end")
            self.wordlist_entry.insert(0, filepath)
            self.update_preview()

    def update_preview(self, event=None):
        url = self.url_entry.get().strip() or "https://target.com/FUZZ"
        wordlist = self.wordlist_entry.get().strip() or "wordlist.txt"
        fc = self.fc_entry.get().strip()
        ext = self.ext_entry.get().strip()
        
        cmd = f"ffuf -u {url} -w \"{wordlist}\""
        if fc:
            cmd += f" -fc {fc}"
        if ext:
            cmd += f" -e {ext}"
            
        self.cmd_preview.update_command(cmd)

    def start_scan(self):
        url = self.url_entry.get().strip()
        wordlist = self.wordlist_entry.get().strip()
        fc = self.fc_entry.get().strip()
        ext = self.ext_entry.get().strip()

        if not url or "FUZZ" not in url:
            self.terminal.write("[!] Error: Target URL must contain the 'FUZZ' keyword (e.g., http://example.com/FUZZ).\n", "stderr")
            return
            
        if not wordlist or not os.path.exists(wordlist):
            self.terminal.write("[!] Error: Valid wordlist path is required.\n", "stderr")
            return

        ffuf_bin = get_bin_path("ffuf")
        if not os.path.exists(ffuf_bin):
            self.terminal.write(f"[!] Critical: ffuf.exe not found in {ffuf_bin}\nPlease download FFUF and place it in the bin/ folder.\n", "stderr")
            return

        # Build command array
        cmd = [ffuf_bin, "-s", "-u", url, "-w", wordlist]
        
        if fc:
            cmd.extend(["-fc", fc])
        if ext:
            cmd.extend(["-e", ext])
            
        # UI State Updates
        self.run_btn.configure(state="disabled", text="Scanning...")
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
        self.run_btn.configure(state="normal", text="Launch Fuzzer")
        self.stop_btn.configure(state="disabled")
        
        if return_code == 0:
            self.terminal.set_status("FINISHED", theme.ACCENT_GREEN)
        else:
            self.terminal.set_status("ABORTED", theme.ACCENT_RED)