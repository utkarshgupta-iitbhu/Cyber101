
"""
OPSEC Profiler GUI Tab.
Dashboard for pre-flight identity and footprint verification.
"""
import customtkinter as ctk
import threading
import json

from gui import theme
from gui.components.info_header import Info101Header
from gui.components.terminal_output import CyberTerminal
from core.tools.opsec import OpsecProfiler

class OpsecTab(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")

        # 1. Educational Header
        self.info_header = Info101Header(
            self,
            tool_name="OPSEC & Footprint Profiler",
            concept="Cross-references your local hardware network configuration with how target servers actually see you on the open internet.",
            why_use="Check what local and public network services can observe before an authorized assessment or privacy-sensitive activity.",
            pro_tip="Treat public IP, ISP, location, and VPN indicators as telemetry from third-party services, not as a guarantee of anonymity."
        )
        self.info_header.pack(fill="x", pady=(0, 15))

        # 2. Action Bar
        self.action_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.action_frame.pack(fill="x", padx=2, pady=(0, 15))
        
        self.refresh_btn = ctk.CTkButton(
            self.action_frame, 
            text="Run OPSEC Check", 
            width=150, 
            font=ctk.CTkFont(weight="bold"), 
            fg_color=theme.ACCENT_CYAN_DIM, 
            hover_color=theme.ACCENT_CYAN, 
            command=self.start_profiling
        )
        self.refresh_btn.pack(side="left")

        # 3. Dashboard Display Area
        self.dashboard = ctk.CTkFrame(self, fg_color="transparent")
        self.dashboard.pack(fill="x", pady=(0, 15))
        self.dashboard.grid_columnconfigure(0, weight=1)
        self.dashboard.grid_columnconfigure(1, weight=1)

        # Card 1: Local Identity
        self.local_card = self._create_card(self.dashboard, "Internal Identity (Local)", 0, 0)
        self.local_text = ctk.CTkTextbox(self.local_card, height=120, fg_color="transparent", text_color=theme.TEXT_PRIMARY, font=ctk.CTkFont(family="Consolas", size=12))
        self.local_text.pack(fill="both", expand=True, padx=10, pady=10)
        self.local_text.insert("0.0", "Waiting for scan...")
        self.local_text.configure(state="disabled")

        # Card 2: Public Identity
        self.public_card = self._create_card(self.dashboard, "External Footprint (Public)", 0, 1)
        self.public_text = ctk.CTkTextbox(self.public_card, height=120, fg_color="transparent", text_color=theme.TEXT_PRIMARY, font=ctk.CTkFont(family="Consolas", size=12))
        self.public_text.pack(fill="both", expand=True, padx=10, pady=10)
        self.public_text.insert("0.0", "Waiting for scan...")
        self.public_text.configure(state="disabled")

        # 4. Terminal Output (For raw JSON dumps)
        self.terminal = CyberTerminal(self, title="Raw Threat Intel Dump")
        self.terminal.pack(fill="both", expand=True, padx=2, pady=(0, 2))

    def _create_card(self, parent, title, row, col):
        card = ctk.CTkFrame(parent, fg_color=theme.SURFACE_CARD, corner_radius=10)
        card.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
        
        lbl = ctk.CTkLabel(card, text=title, font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12, weight="bold"), text_color=theme.ACCENT_AMBER)
        lbl.pack(anchor="w", padx=15, pady=(10, 0))
        
        ctk.CTkFrame(card, height=1, fg_color=theme.SURFACE_HOVER).pack(fill="x", padx=15, pady=5)
        return card

    def update_textbox(self, textbox, content):
        textbox.configure(state="normal")
        textbox.delete("0.0", "end")
        textbox.insert("0.0", content)
        textbox.configure(state="disabled")

    def start_profiling(self):
        self.refresh_btn.configure(state="disabled", text="Profiling...")
        self.terminal.clear()
        self.terminal.set_status("GATHERING TELEMETRY", theme.ACCENT_AMBER)
        
        self.update_textbox(self.local_text, "Interrogating local hardware...")
        self.update_textbox(self.public_text, "Reaching out to mirror servers...")

        # Run in background to keep GUI responsive
        threading.Thread(target=self._profiling_thread, daemon=True).start()

    def _profiling_thread(self):
        engine = OpsecProfiler()
        
        # 1. Get Local Data
        local = engine.get_local_identity()
        local_display = (
            f"Hostname   : {local.get('hostname')}\n"
            f"OS         : {local.get('os')}\n"
            f"Local IP   : {local.get('local_ip')}\n"
            f"MAC Addr   : {local.get('mac_address')}\n"
        )
        self.after(0, lambda: self.update_textbox(self.local_text, local_display))
        self.after(0, lambda: self.terminal.write("[+] Local hardware interrogation complete.\n"))

        # 2. Get Public Data
        public = engine.get_public_identity()
        if "error" in public:
            pub_display = f"Network Error:\n{public['error']}"
            self.after(0, lambda: self.terminal.write(f"[X] {public['error']}\n", "stderr"))
        else:
            # Extract key OPSEC data
            ip = public.get("ip", "Unknown")
            isp = public.get("connection", {}).get("isp", "Unknown")
            city = public.get("city", "Unknown")
            country = public.get("country", "Unknown")
            
            # Extract Threat Intel (VPN/Proxy)
            security = public.get("security", {})
            is_vpn = security.get("vpn", False)
            is_proxy = security.get("proxy", False)
            is_tor = security.get("tor", False)
            
            opsec_warning = "⚠️ EXPOSED" if not (is_vpn or is_proxy or is_tor) else "✅ MASKED"

            pub_display = (
                f"Public IP  : {ip}\n"
                f"ISP        : {isp}\n"
                f"Location   : {city}, {country}\n"
                f"OPSEC      : {opsec_warning} (VPN: {is_vpn} | Proxy: {is_proxy})\n"
            )
            
            # Dump raw JSON to terminal for advanced users
            raw_dump = json.dumps(public, indent=2)
            self.after(0, lambda: self.terminal.write(f"\n[*] RAW EXTERNAL FOOTPRINT DUMP:\n{raw_dump}\n"))

        self.after(0, lambda: self.update_textbox(self.public_text, pub_display))
        self.after(0, self._on_complete)

    def _on_complete(self):
        self.refresh_btn.configure(state="normal", text="Run OPSEC Check")
        self.terminal.set_status("PROFILE COMPLETE", theme.ACCENT_GREEN)