"""Universal local file password brute-forcer tab."""
import threading
from tkinter import filedialog

import customtkinter as ctk

from core.paths import get_wordlist_path
from core.tools.brute_forcer import BruteForceResult, brute_force_password, worker_count
from gui import theme
from gui.components.command_preview import CommandPreviewBar
from gui.components.info_header import Info101Header
from gui.components.terminal_output import CyberTerminal


class UniversalBruteForcerTab(ctk.CTkFrame):
	def __init__(self, parent):
		super().__init__(parent, fg_color="transparent")
		self.cancel_event = threading.Event()
		self.worker = None

		self.info_header = Info101Header(
			self,
			tool_name="Universal Offline Brute-Forcer",
			concept="Attempts passwords against encrypted ZIP, PDF, Microsoft Office, and 7z files using the local master_rockyou.txt wordlist.",
			why_use="The file signature is inspected first, then the matching native handler tests candidates against an encrypted local file. The wordlist is streamed in small batches and the worker count adapts to available CPU cores.",
			pro_tip="Use this only for files you own or are explicitly authorized to test. Modern encryption can make each attempt deliberately slow, so a curated wordlist improves the chance of an early match but cannot defeat strong random passwords.",
		)
		self.info_header.pack(fill="x", pady=(0, 15))

		self.controls = ctk.CTkFrame(self, fg_color=theme.SURFACE_CARD, corner_radius=10)
		self.controls.pack(fill="x", pady=(0, 15), padx=2)
		ctk.CTkLabel(self.controls, text="Encrypted File:", font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12, weight="bold"), text_color=theme.TEXT_PRIMARY).grid(row=0, column=0, padx=15, pady=15, sticky="w")
		self.file_entry = ctk.CTkEntry(self.controls, font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12), placeholder_text="Select a ZIP, PDF, Office, or 7z file")
		self.file_entry.grid(row=0, column=1, padx=(0, 10), pady=15, sticky="ew")
		self.file_entry.bind("<Return>", lambda _event: self.start_brute_force())
		self.browse_btn = ctk.CTkButton(self.controls, text="Browse File", width=100, fg_color=theme.SURFACE_HOVER, hover_color=theme.SURFACE_ACTIVE, command=self.browse_file)
		self.browse_btn.grid(row=0, column=2, padx=(0, 15), pady=15)

		self.stop_btn = ctk.CTkButton(self.controls, text="Stop Brute-Force", width=125, fg_color=theme.ACCENT_RED, hover_color="#E11D48", command=self.stop_brute_force, state="disabled")
		self.stop_btn.grid(row=1, column=1, padx=(0, 10), pady=(0, 15), sticky="e")
		self.run_btn = ctk.CTkButton(self.controls, text="Start Brute-Force", width=135, font=ctk.CTkFont(weight="bold"), fg_color=theme.ACCENT_CYAN_DIM, hover_color=theme.ACCENT_CYAN, command=self.start_brute_force)
		self.run_btn.grid(row=1, column=2, padx=(0, 15), pady=(0, 15))
		self.controls.columnconfigure(1, weight=1)

		self.cmd_preview = CommandPreviewBar(self, initial_cmd="offline-brute-force <file> --wordlist wordlists/master_rockyou.txt")
		self.cmd_preview.pack(fill="x", pady=(0, 15), padx=2)
		self.terminal = CyberTerminal(self, title="Offline Brute-Force Output")
		self.terminal.pack(fill="both", expand=True, padx=2, pady=(0, 2))

	def browse_file(self):
		file_path = filedialog.askopenfilename(title="Select Encrypted File", filetypes=[("Supported files", "*.zip *.pdf *.7z *.doc *.docx *.xls *.xlsx *.ppt *.pptx"), ("All files", "*.*")])
		if file_path:
			self.file_entry.delete(0, "end")
			self.file_entry.insert(0, file_path)

	def start_brute_force(self):
		file_path = self.file_entry.get().strip()
		if not file_path:
			self.terminal.write("[!] Select an encrypted file first.\n", "stderr")
			return

		self.cancel_event.clear()
		self.run_btn.configure(state="disabled", text="Brute-Forcing...")
		self.stop_btn.configure(state="normal")
		self.file_entry.configure(state="disabled")
		self.browse_btn.configure(state="disabled")
		self.terminal.clear()
		self.terminal.set_status("RUNNING", theme.ACCENT_AMBER)
		self.terminal.write(f"[*] Using {worker_count()} worker processes.\n")
		self.terminal.write("[*] Streaming wordlist in bounded batches. Progress appears after each completed batch.\n")
		self.worker = threading.Thread(target=self._run_brute_force, args=(file_path,), daemon=True)
		self.worker.start()

	def _run_brute_force(self, file_path):
		try:
			result = brute_force_password(file_path, get_wordlist_path("master_rockyou.txt"), progress_callback=lambda count: self.after(0, self.show_progress, count), cancel_event=self.cancel_event)
			self.after(0, self.show_result, result)
		except (OSError, ValueError, ImportError) as error:
			self.after(0, self.show_error, str(error))

	def show_progress(self, count):
		self.terminal.write(f"[*] Tested {count:,} candidates...\n")

	def show_result(self, result: BruteForceResult):
		if result.cancelled:
			self.terminal.write("[!] Brute-force stopped.\n", "stderr")
			self.terminal.set_status("STOPPED", theme.ACCENT_AMBER)
		elif result.password is not None:
			self.terminal.write(f"[+] Password found for {result.format_name}: {result.password}\n")
			self.terminal.write(f"[*] Candidates tested: {result.checked:,}\n")
			self.terminal.set_status("FOUND", theme.ACCENT_GREEN)
		else:
			self.terminal.write(f"[-] No password found in master_rockyou.txt for {result.format_name}.\n")
			self.terminal.write(f"[*] Candidates tested: {result.checked:,}\n")
			self.terminal.set_status("NOT FOUND", theme.ACCENT_AMBER)
		self.restore_controls()

	def show_error(self, message):
		self.terminal.write(f"[X] Brute-force error: {message}\n", "stderr")
		self.terminal.set_status("ERROR", theme.ACCENT_RED)
		self.restore_controls()

	def stop_brute_force(self):
		self.cancel_event.set()
		self.stop_btn.configure(state="disabled")

	def restore_controls(self):
		self.run_btn.configure(state="normal", text="Start Brute-Force")
		self.stop_btn.configure(state="disabled")
		self.file_entry.configure(state="normal")
		self.browse_btn.configure(state="normal")
