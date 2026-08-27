"""HIBP Pwned Passwords GUI tab."""
import threading

import customtkinter as ctk

from core.tools.hibp_checker import HIBPCheckError, HIBPResult, check_password
from gui import theme
from gui.components.command_preview import CommandPreviewBar
from gui.components.info_header import Info101Header
from gui.components.terminal_output import CyberTerminal


class HIBPCheckerTab(ctk.CTkFrame):
	def __init__(self, parent):
		super().__init__(parent, fg_color="transparent")
		self.worker = None

		self.info_header = Info101Header(
			self,
			tool_name="HIBP Pwned Passwords",
			concept="Checks whether a password has appeared in known breaches using HIBP's free Pwned Passwords service.",
			why_use="The password is hashed locally with SHA-1. Only the first 5 hash characters are sent over HTTPS. HIBP returns matching suffixes and counts, then this app compares the full hash locally. The plaintext password and full hash are never sent or stored.",
			pro_tip="This is privacy-preserving, but not fully offline: one anonymous hash-prefix request is made to HIBP. A match means the password should be changed anywhere it was reused.",
		)
		self.info_header.pack(fill="x", pady=(0, 15))

		self.controls = ctk.CTkFrame(self, fg_color=theme.SURFACE_CARD, corner_radius=10)
		self.controls.pack(fill="x", pady=(0, 15), padx=2)

		ctk.CTkLabel(
			self.controls,
			text="Password:",
			font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12, weight="bold"),
			text_color=theme.TEXT_PRIMARY,
		).grid(row=0, column=0, padx=15, pady=15, sticky="w")

		self.password_entry = ctk.CTkEntry(
			self.controls,
			show="*",
			font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12),
			text_color=theme.TEXT_SECONDARY,
			placeholder_text="Enter password to check",
		)
		self.password_entry.grid(row=0, column=1, padx=(0, 10), pady=15, sticky="ew")
		self.password_entry.bind("<Return>", lambda _event: self.start_check())

		self.check_btn = ctk.CTkButton(
			self.controls,
			text="Check Exposure",
			font=ctk.CTkFont(weight="bold"),
			fg_color=theme.ACCENT_CYAN_DIM,
			hover_color=theme.ACCENT_CYAN,
			command=self.start_check,
		)
		self.check_btn.grid(row=0, column=2, padx=(0, 15), pady=15)
		self.controls.columnconfigure(1, weight=1)

		self.cmd_preview = CommandPreviewBar(
			self,
			initial_cmd="GET https://api.pwnedpasswords.com/range/<first-5-sha1-chars> (k-anonymous)",
		)
		self.cmd_preview.pack(fill="x", pady=(0, 15), padx=2)

		self.terminal = CyberTerminal(self, title="HIBP Exposure Check")
		self.terminal.pack(fill="both", expand=True, padx=2, pady=(0, 2))

	def start_check(self):
		password = self.password_entry.get()
		if not password:
			self.terminal.clear()
			self.terminal.write("[!] Enter a password to check.\n", "stderr")
			return
		if self.worker and self.worker.is_alive():
			return

		self.check_btn.configure(state="disabled", text="Checking...")
		self.terminal.clear()
		self.terminal.set_status("CHECKING", theme.ACCENT_AMBER)
		self.terminal.write("[*] Hashing locally and querying HIBP by k-anonymity...\n")
		self.worker = threading.Thread(target=self._run_check, args=(password,), daemon=True)
		self.worker.start()

	def _run_check(self, password: str):
		try:
			result = check_password(password)
			self.after(0, self._show_result, result)
		except (HIBPCheckError, ValueError) as error:
			self.after(0, self._show_error, str(error))

	def _show_result(self, result: HIBPResult):
		if result.found:
			self.terminal.write("[HIBP] Password found in known breach data.\n", "stderr")
			self.terminal.write(f"[COUNT] Seen {result.count:,} times.\n")
			self.terminal.write(f"[RISK] {result.severity}. Treat it as publicly known.\n", "stderr")
			self.terminal.write("[ACTION] Change it anywhere it was reused.\n")
			self.terminal.set_status("EXPOSED", theme.ACCENT_RED)
		else:
			self.terminal.write("[HIBP] No match found in the Pwned Passwords dataset.\n")
			self.terminal.write("[RISK] No known match, but this does not prove the password is safe.\n")
			self.terminal.set_status("NO MATCH", theme.ACCENT_GREEN)
		self.check_btn.configure(state="normal", text="Check Exposure")

	def _show_error(self, message: str):
		self.terminal.write(f"[X] {message}\n", "stderr")
		self.terminal.set_status("ERROR", theme.ACCENT_RED)
		self.check_btn.configure(state="normal", text="Check Exposure")
