"""Local RockYou password predictability and strength tab."""
import threading
import customtkinter as ctk

from core.paths import get_wordlist_path
from core.tools.rockyou_matcher import PasswordEvaluation, evaluate_password
from gui import theme
from gui.components.command_preview import CommandPreviewBar
from gui.components.info_header import Info101Header
from gui.components.terminal_output import CyberTerminal


class PasswordsTab(ctk.CTkFrame):
	def __init__(self, parent):
		super().__init__(parent, fg_color="transparent")
		self.cancel_event = threading.Event()
		self.worker = None

		self.info_header = Info101Header(
			self,
			tool_name="Local RockYou",
			concept="Checks a password against the local master_rockyou corpus and evaluates basic password-strength requirements.",
			why_use="A corpus match means the password may have appeared in a breach or may be a predictable string. It is not a strength score.",
			pro_tip="This module is completely offline. Your password is compared only with the bundled local corpus and basic strength checks.",
		)
		self.info_header.pack(fill="x", pady=(0, 15))

		self.controls = ctk.CTkFrame(self, fg_color=theme.SURFACE_CARD, corner_radius=8)
		self.controls.pack(fill="x", pady=(0, 15), padx=2)

		self.password_label = ctk.CTkLabel(
			self.controls,
			text="Password:",
			font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12, weight="bold"),
			text_color=theme.TEXT_PRIMARY,
		)
		self.password_label.grid(row=0, column=0, padx=15, pady=15, sticky="w")

		self.password_entry = ctk.CTkEntry(
			self.controls,
			show="*",
			font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12),
			text_color=theme.TEXT_SECONDARY,
		)
		self.password_entry.grid(row=0, column=1, padx=(0, 10), pady=15, sticky="ew")
		self.password_entry.bind("<Return>", lambda _event: self.evaluate())

		self.evaluate_btn = ctk.CTkButton(
			self.controls,
			text="Evaluate",
			font=ctk.CTkFont(weight="bold"),
			fg_color=theme.ACCENT_CYAN_DIM,
			hover_color=theme.ACCENT_CYAN,
			command=self.evaluate,
		)
		self.evaluate_btn.grid(row=0, column=2, padx=(0, 15), pady=15)
		self.controls.columnconfigure(1, weight=1)

		self.cmd_preview = CommandPreviewBar(self, initial_cmd="local-rockyou-check <password> (offline)")
		self.cmd_preview.pack(fill="x", pady=(0, 15), padx=2)

		self.terminal = CyberTerminal(self, title="Local Password Evaluation")
		self.terminal.pack(fill="both", expand=True, padx=2, pady=(0, 2))

	def evaluate(self):
		password = self.password_entry.get()
		if not password:
			self.terminal.clear()
			self.terminal.write("[!] Enter a password to evaluate.\n", "stderr")
			return
		if self.worker and self.worker.is_alive():
			self.cancel_event.set()
			return

		wordlist_path = get_wordlist_path("master_rockyou.txt")
		self.cancel_event.clear()
		self.evaluate_btn.configure(state="disabled", text="Evaluating...")
		self.terminal.clear()
		self.terminal.set_status("RUNNING", theme.ACCENT_AMBER)
		self.terminal.write("[*] Running both checks locally...\n")

		self.worker = threading.Thread(
			target=self._run_evaluation,
			args=(password, wordlist_path),
			daemon=True,
		)
		self.worker.start()

	def _run_evaluation(self, password: str, wordlist_path: str):
		try:
			result = evaluate_password(
				password,
				wordlist_path,
				cancel_event=self.cancel_event,
				progress_callback=lambda count: self.after(0, self._show_progress, count),
			)
			self.after(0, self._show_result, result)
		except (OSError, UnicodeError) as error:
			self.after(0, self._show_error, str(error))

	def _show_progress(self, count: int):
		self.terminal.write(f"[*] Scanned {count:,} entries...\n")

	def _show_result(self, result: PasswordEvaluation):
		if self.cancel_event.is_set():
			self.terminal.write("[!] Evaluation cancelled.\n", "stderr")
			self.terminal.set_status("CANCELLED", theme.ACCENT_AMBER)
		else:
			corpus_result = "FOUND in the local corpus" if result.found_in_corpus else "not found in the local corpus"
			self.terminal.write(f"[CORPUS] {corpus_result}.\n")
			if result.found_in_corpus:
				self.terminal.write("[!] This may indicate breach exposure or a predictable string.\n", "stderr")
			self.terminal.write(
				f"[STRENGTH] {result.strength_label} ({result.strength_score}/100)\n"
			)
			self.terminal.write(f"[ENTROPY] Estimated {result.entropy_bits:.1f} bits.\n")
			for requirement, passed in result.checks.items():
				self.terminal.write(f"  [{'OK' if passed else '  '}] {requirement}\n")
			if result.found_in_corpus:
				self.terminal.write("[!] Final assessment: do not use this password.\n", "stderr")
			elif not result.checks["No common sequences"] or not result.checks["No repeated characters"]:
				self.terminal.write("[!] Predictable patterns reduce the estimated strength.\n", "stderr")
			else:
				self.terminal.write("[*] Not found here does not prove it was never breached.\n")
			self.terminal.write(f"[*] Entries scanned: {result.scanned_entries:,}\n")
			self.terminal.set_status("FINISHED", theme.ACCENT_GREEN)
		self.evaluate_btn.configure(state="normal", text="Evaluate")

	def _show_error(self, message: str):
		self.terminal.write(f"[X] Could not read master_rockyou.txt: {message}\n", "stderr")
		self.terminal.set_status("ERROR", theme.ACCENT_RED)
		self.evaluate_btn.configure(state="normal", text="Evaluate")
