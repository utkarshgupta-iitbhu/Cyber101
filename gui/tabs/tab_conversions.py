"""
Conversions & Encodings GUI Tab.
Provides offline payload manipulation, transformations, and full copyable hash generation.
"""
import customtkinter as ctk

from gui import theme
from gui.components.info_header import Info101Header
from core.tools.conversions import ConversionEngine


class ConversionsTab(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")

        # 1. Educational Header
        self.info_header = Info101Header(
            self,
            tool_name="Conversions & Data Transformer",
            concept="Transforms, decodes, and analyzes payload representations across essential security and CTF encoding formats.",
            why_use="Use the offline transformer to inspect encoded strings, tokens, timestamps, and hashes without sending the input to an external service.",
            pro_tip="Type in the left box to convert in real time. Hashes for the raw input payload are generated continuously below."
        )
        self.info_header.pack(fill="x", pady=(0, 10))

        # 2. Control Bar
        self.controls = ctk.CTkFrame(self, fg_color=theme.SURFACE_CARD, corner_radius=10)
        self.controls.pack(fill="x", pady=(0, 10), padx=2)

        ctk.CTkLabel(
            self.controls,
            text="Scheme:",
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12, weight="bold"),
            text_color=theme.TEXT_PRIMARY,
        ).grid(row=0, column=0, padx=(15, 5), pady=10, sticky="w")

        self.modes = [
            "Base64",
            "Hex",
            "URL Encoding",
            "Full URL (Hex All)",
            "ROT13",
            "Caesar Cipher",
            "JWT Unpacker",
            "Unix Timestamp",
        ]
        self.mode_var = ctk.StringVar(value="Base64")
        self.mode_dropdown = ctk.CTkOptionMenu(
            self.controls,
            values=self.modes,
            variable=self.mode_var,
            command=self._on_mode_changed,
            fg_color=theme.SURFACE_ACTIVE,
            button_color=theme.SURFACE_HOVER,
            text_color=theme.TEXT_PRIMARY,
        )
        self.mode_dropdown.grid(row=0, column=1, padx=(0, 15), pady=10)

        self.action_var = ctk.StringVar(value="Encode")
        self.action_toggle = ctk.CTkSegmentedButton(
            self.controls,
            values=["Encode", "Decode"],
            variable=self.action_var,
            command=lambda _: self.execute_conversion(),
            selected_color=theme.ACCENT_CYAN_DIM,
            selected_hover_color=theme.ACCENT_CYAN,
        )
        self.action_toggle.grid(row=0, column=2, padx=(0, 15), pady=10)

        self.extra_param_entry = ctk.CTkEntry(
            self.controls,
            width=110,
            placeholder_text="Shift (e.g. 3)",
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12),
        )
        self.extra_param_entry.grid(row=0, column=3, padx=(0, 15), pady=10)
        self.extra_param_entry.grid_remove()

        self.swap_btn = ctk.CTkButton(
            self.controls,
            text="⇄ Swap",
            width=75,
            fg_color=theme.SURFACE_HOVER,
            hover_color=theme.SURFACE_ACTIVE,
            command=self.swap_panes,
        )
        self.swap_btn.grid(row=0, column=4, padx=(0, 10), pady=10)

        self.copy_btn = ctk.CTkButton(
            self.controls,
            text="Copy Output",
            width=100,
            fg_color=theme.ACCENT_CYAN_DIM,
            hover_color=theme.ACCENT_CYAN,
            command=self.copy_output,
        )
        self.copy_btn.grid(row=0, column=5, padx=(0, 15), pady=10)

        # 3. Two-Pane Workspace
        self.workspace = ctk.CTkFrame(self, fg_color="transparent")
        self.workspace.pack(fill="both", expand=True, pady=(0, 10))
        self.workspace.grid_columnconfigure(0, weight=1)
        self.workspace.grid_columnconfigure(1, weight=1)
        self.workspace.grid_rowconfigure(0, weight=1)

        # Left: Input
        self.input_card = ctk.CTkFrame(self.workspace, fg_color=theme.SURFACE_CARD, corner_radius=10)
        self.input_card.grid(row=0, column=0, padx=(0, 5), sticky="nsew")

        ctk.CTkLabel(
            self.input_card,
            text="INPUT",
            font=ctk.CTkFont(family=theme.FONT_MONO, size=11, weight="bold"),
            text_color=theme.ACCENT_AMBER,
        ).pack(anchor="w", padx=15, pady=(10, 5))

        self.input_text = ctk.CTkTextbox(
            self.input_card,
            font=ctk.CTkFont(family="Consolas", size=12),
            text_color=theme.TEXT_PRIMARY,
            fg_color=theme.BG_DARK,
        )
        self.input_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.input_text.bind("<KeyRelease>", lambda _: self.execute_conversion())

        # Right: Output
        self.output_card = ctk.CTkFrame(self.workspace, fg_color=theme.SURFACE_CARD, corner_radius=10)
        self.output_card.grid(row=0, column=1, padx=(5, 0), sticky="nsew")

        ctk.CTkLabel(
            self.output_card,
            text="OUTPUT",
            font=ctk.CTkFont(family=theme.FONT_MONO, size=11, weight="bold"),
            text_color=theme.ACCENT_GREEN,
        ).pack(anchor="w", padx=15, pady=(10, 5))

        self.output_text = ctk.CTkTextbox(
            self.output_card,
            font=ctk.CTkFont(family="Consolas", size=12),
            text_color=theme.TEXT_PRIMARY,
            fg_color=theme.BG_DARK,
        )
        self.output_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # 4. Hash Inspector Card
        self.hash_card = ctk.CTkFrame(self, fg_color=theme.SURFACE_CARD, corner_radius=10)
        self.hash_card.pack(fill="x", padx=2, pady=(0, 2))
        self.hash_card.grid_columnconfigure(1, weight=1)

        self.hash_entries = {}
        for idx, h_name in enumerate(["MD5", "SHA-1", "SHA-256", "NTLM"]):
            ctk.CTkLabel(
                self.hash_card,
                text=f"{h_name}:",
                width=65,
                anchor="w",
                font=ctk.CTkFont(family=theme.FONT_MONO, size=11, weight="bold"),
                text_color=theme.TEXT_MUTED,
            ).grid(row=idx, column=0, padx=(15, 5), pady=3, sticky="w")

            entry = ctk.CTkEntry(
                self.hash_card,
                height=26,
                font=ctk.CTkFont(family="Consolas", size=11),
                text_color=theme.TEXT_PRIMARY,
                fg_color=theme.BG_DARK,
            )
            entry.grid(row=idx, column=1, padx=(0, 5), pady=3, sticky="ew")
            entry.configure(state="readonly")

            btn = ctk.CTkButton(
                self.hash_card,
                text="Copy",
                width=55,
                height=24,
                font=ctk.CTkFont(family=theme.FONT_FAMILY, size=10, weight="bold"),
                fg_color=theme.SURFACE_HOVER,
                hover_color=theme.SURFACE_ACTIVE,
                command=lambda name=h_name: self.copy_single_hash(name),
            )
            btn.grid(row=idx, column=2, padx=(0, 15), pady=3)

            self.hash_entries[h_name] = {"entry": entry, "button": btn}

        self.extra_param_entry.bind("<KeyRelease>", lambda _: self.execute_conversion())

    def _on_mode_changed(self, mode: str):
        if mode == "Caesar Cipher":
            self.extra_param_entry.grid()
        else:
            self.extra_param_entry.grid_remove()

        if mode in ["JWT Unpacker", "ROT13"]:
            self.action_toggle.configure(state="disabled")
        else:
            self.action_toggle.configure(state="normal")

        if mode == "Unix Timestamp":
            self.input_text.configure(
                placeholder_text="Enter 'YYYY-MM-DD HH:MM:SS' (to encode) or epoch integer (to decode)"
            )
        else:
            self.input_text.configure(placeholder_text="")

        self.execute_conversion()

    def execute_conversion(self):
        input_data = self.input_text.get("1.0", "end-1c")
        mode = self.mode_var.get()
        action = self.action_var.get().lower()
        param = self.extra_param_entry.get().strip()

        result = ConversionEngine.transform(input_data, mode, action, param)

        self.output_text.delete("1.0", "end")
        self.output_text.insert("1.0", result)

        if input_data:
            hashes = ConversionEngine.calculate_hashes(input_data)
            for h_name, data in self.hash_entries.items():
                val = hashes.get(h_name, "")
                entry = data["entry"]
                entry.configure(state="normal")
                entry.delete(0, "end")
                entry.insert(0, val)
                entry.configure(state="readonly")
        else:
            for data in self.hash_entries.values():
                entry = data["entry"]
                entry.configure(state="normal")
                entry.delete(0, "end")
                entry.configure(state="readonly")

    def copy_single_hash(self, h_name: str):
        entry = self.hash_entries[h_name]["entry"]
        btn = self.hash_entries[h_name]["button"]
        val = entry.get()
        if val:
            self.clipboard_clear()
            self.clipboard_append(val)
            btn.configure(text="Copied!")
            self.after(1000, lambda: btn.configure(text="Copy"))

    def swap_panes(self):
        out_data = self.output_text.get("1.0", "end-1c")
        self.input_text.delete("1.0", "end")
        self.input_text.insert("1.0", out_data)

        current = self.action_var.get()
        self.action_var.set("Decode" if current == "Encode" else "Encode")
        self.execute_conversion()

    def copy_output(self):
        output = self.output_text.get("1.0", "end-1c")
        if output:
            self.clipboard_clear()
            self.clipboard_append(output)
            self.copy_btn.configure(text="Copied!")
            self.after(1200, lambda: self.copy_btn.configure(text="Copy Output"))