"""
Web-Check GUI Tab.
Performs authorized web and DNS reconnaissance on target domains.
"""
import customtkinter as ctk
import threading

from gui import theme
from gui.components.info_header import Info101Header
from gui.components.command_preview import CommandPreviewBar
from gui.components.terminal_output import CyberTerminal
from core.tools.web_recon import WebReconEngine


class WebCheckTab(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        
        # 1. Educational Header
        self.info_header = Info101Header(
            self,
            tool_name="Web Recon",
            concept="Performs authorized web and DNS reconnaissance, including IP infrastructure, DNS, WHOIS, email security, subdomains, security headers, and common-port checks.",
            why_use="Use it to review the public attack surface of systems you own or are authorized to assess. Findings are signals for review, not automatic proof of a vulnerability.",
            pro_tip="Reconnaissance makes network requests and checks common ports. Use an approved target and expect some services to rate-limit or block automated requests."
        )
        self.info_header.pack(fill="x", pady=(0, 15))

        # 2. Control Panel
        self.controls = ctk.CTkFrame(self, fg_color=theme.SURFACE_CARD, corner_radius=10)
        self.controls.pack(fill="x", pady=(0, 15), padx=2)

        self.target_lbl = ctk.CTkLabel(self.controls, text="Target Domain/URL:", font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12, weight="bold"), text_color=theme.TEXT_PRIMARY)
        self.target_lbl.grid(row=0, column=0, padx=15, pady=15, sticky="w")

        self.target_entry = ctk.CTkEntry(self.controls, width=350, font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12), placeholder_text="example.com or https://example.com")
        self.target_entry.grid(row=0, column=1, padx=(0, 10), pady=15, sticky="ew")
        
        self.target_entry.bind("<Return>", lambda event: self.run_recon())

        self.run_btn = ctk.CTkButton(self.controls, text="Run Web Recon", font=ctk.CTkFont(weight="bold"), fg_color=theme.ACCENT_CYAN_DIM, hover_color=theme.ACCENT_CYAN, command=self.run_recon)
        self.run_btn.grid(row=0, column=2, padx=(10, 15), pady=15)

        self.controls.columnconfigure(1, weight=1)

        # 3. CLI Command Preview
        self.cmd_preview = CommandPreviewBar(self, initial_cmd="python web_recon.py <target>")
        self.cmd_preview.pack(fill="x", pady=(0, 15), padx=2)

        # 4. Terminal Output
        self.terminal = CyberTerminal(self, title="Reconnaissance Logs")
        self.terminal.pack(fill="both", expand=True, padx=2, pady=(0, 2))

    def run_recon(self):
        target = self.target_entry.get().strip()
        if not target:
            self.terminal.write("[!] Please enter a valid target domain.\n", "stderr")
            return

        self.cmd_preview.update_command(f"curl -I {target} && nslookup {target}")
        self.run_btn.configure(state="disabled")
        self.terminal.clear()
        self.terminal.set_status("RUNNING", theme.ACCENT_AMBER)

        threading.Thread(target=self._recon_thread, args=(target,), daemon=True).start()

    def _recon_thread(self, target):
        engine = WebReconEngine(logger_callback=lambda text: self.after(0, self.terminal.write, text))
        try:
            engine.run_recon(target)
            self.after(0, self.terminal.set_status, "FINISHED", theme.ACCENT_GREEN)
        except Exception as e:
            self.after(0, self.terminal.write, f"\n[X] Fatal Error during recon: {str(e)}\n", "stderr")
            self.after(0, self.terminal.set_status, "ERROR", theme.ACCENT_RED)
        finally:
            self.after(0, lambda: self.run_btn.configure(state="normal"))