"""
Main Application Window & Modern Sidebar Router.
"""
import customtkinter as ctk
from gui import theme
from gui.tabs.tab_exiftool import ExifToolTab
from gui.tabs.tab_stego import StegoVaultTab
from gui.tabs.tab_settings import SettingsTab
from gui.tabs.tab_web_check import WebCheckTab
from gui.tabs.tab_holehe import HoleheTab
from gui.tabs.tab_ffuf import FFUFTab
from gui.tabs.tab_maigret import MaigretTab
from gui.tabs.tab_passwords import PasswordsTab
from gui.tabs.tab_hibp import HIBPCheckerTab
from gui.tabs.tab_brute_forcer import UniversalBruteForcerTab
from gui.tabs.tab_opsec import OpsecTab
from gui.tabs.tab_conversions import ConversionsTab
from gui.tabs.tab_h8mail import H8mailTab

ctk.set_appearance_mode("dark")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Cyber 101 Toolkit — Security & Forensics Suite")
        self.geometry("1180x780")
        self.minsize(980, 640)
        self.configure(fg_color=theme.BG_DARK)

        # Layout: Column 0 = Sidebar, Column 1 = Main Canvas
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # ==========================================
        # LEFT PANE: Modern Sidebar
        # ==========================================
        self.sidebar = ctk.CTkFrame(
            self,
            width=250,
            corner_radius=0,
            fg_color=theme.BG_DARK,
            border_color=theme.BORDER_SUBTLE,
            border_width=1,
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        # --- Sidebar Header / Branding ---
        self.brand_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.brand_frame.pack(fill="x", padx=18, pady=(20, 16))

        self.logo_badge = ctk.CTkLabel(
            self.brand_frame,
            text="🛡️ CYBER 101",
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=16, weight="bold"),
            text_color=theme.TEXT_PRIMARY,
        )
        self.logo_badge.pack(anchor="w")

        self.tagline = ctk.CTkLabel(
            self.brand_frame,
            text="Ethical Hacking & Forensics Lab",
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=11),
            text_color=theme.TEXT_MUTED,
        )
        self.tagline.pack(anchor="w", pady=(2, 0))

        # Divider
        self.divider = ctk.CTkFrame(self.sidebar, height=1, fg_color=theme.BORDER_SUBTLE)
        self.divider.pack(fill="x", padx=16, pady=(0, 10))

        # --- Navigation Structure (Natural Categorization) ---
        self.nav_structure = {
            "RECON & ATTACK": ["Web Recon", "FFUF"],
            "IDENTITY OSINT": ["Maigret", "Holehe", "H8mail"],
            "PASSWORDS & SECRETS": ["HIBP Checker", "Local RockYou", "Universal Brute-Forcer"],
            "FORENSICS": ["Stego Vault", "ExifTool"],
            "UTILITIES": ["Conversions", "What is my IP"],
            "SYSTEM": ["Settings & Auth"],
        }

        self.nav_buttons = {}
        self.current_tool = None

        # Scrollable Navigation Pane
        self.nav_scroll = ctk.CTkScrollableFrame(
            self.sidebar,
            fg_color="transparent",
            scrollbar_button_color=theme.SURFACE_HOVER,
            scrollbar_button_hover_color=theme.SURFACE_ACTIVE,
        )
        self.nav_scroll.pack(fill="both", expand=True, padx=8, pady=(0, 10))

        # Populate Nav Items
        for category, tools in self.nav_structure.items():
            cat_label = ctk.CTkLabel(
                self.nav_scroll,
                text=category,
                font=ctk.CTkFont(family=theme.FONT_MONO, size=10, weight="bold"),
                text_color=theme.TEXT_MUTED,
            )
            cat_label.pack(anchor="w", padx=12, pady=(12, 4))

            for tool in tools:
                btn = ctk.CTkButton(
                    self.nav_scroll,
                    text=f"  {tool}",
                    font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12),
                    fg_color="transparent",
                    text_color=theme.TEXT_SECONDARY,
                    hover_color=theme.SURFACE_HOVER,
                    anchor="w",
                    height=34,
                    corner_radius=6,
                    command=lambda t=tool: self.select_tool(t),
                )
                btn.pack(fill="x", padx=4, pady=1)
                self.nav_buttons[tool] = btn

        # ==========================================
        # RIGHT PANE: Workspace & Content Area
        # ==========================================
        self.main_container = ctk.CTkFrame(self, fg_color=theme.BG_DARK, corner_radius=0)
        self.main_container.grid(row=0, column=1, sticky="nsew", padx=16, pady=16)
        self.main_container.grid_rowconfigure(1, weight=1)
        self.main_container.grid_columnconfigure(0, weight=1)

        # Top Bar: Breadcrumb + Status
        self.topbar = ctk.CTkFrame(self.main_container, fg_color="transparent", height=32)
        self.topbar.grid(row=0, column=0, sticky="ew", pady=(0, 12))

        self.breadcrumb_label = ctk.CTkLabel(
            self.topbar,
            text="Dashboard / Overview",
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=13, weight="bold"),
            text_color=theme.TEXT_PRIMARY,
        )
        self.breadcrumb_label.pack(side="left")

        self.sys_status = ctk.CTkLabel(
            self.topbar,
            text="● SYSTEM READY",
            font=ctk.CTkFont(family=theme.FONT_MONO, size=11, weight="bold"),
            text_color=theme.ACCENT_GREEN,
        )
        self.sys_status.pack(side="right")

        # Workspace Card (Where active tool tabs will render)
        self.workspace = ctk.CTkFrame(
            self.main_container,
            fg_color=theme.SURFACE_CARD,
            border_color=theme.BORDER_SUBTLE,
            border_width=1,
            corner_radius=12,
        )
        self.workspace.grid(row=1, column=0, sticky="nsew")

        # Initial Placeholder View
        self.placeholder_label = ctk.CTkLabel(
            self.workspace,
            text="Select any tool from the sidebar to launch its interface.",
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=14),
            text_color=theme.TEXT_MUTED,
        )
        self.placeholder_label.place(relx=0.5, rely=0.5, anchor="center")

        # Select first tool by default
        self.select_tool("Web Recon")

    def select_tool(self, tool_name: str):
        self.current_tool = tool_name

        # Reset button styles...
        for name, btn in self.nav_buttons.items():
            btn.configure(
                fg_color="transparent", text_color=theme.TEXT_SECONDARY, font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12)
            )

        # Highlight active button...
        active_btn = self.nav_buttons.get(tool_name)
        if active_btn:
            active_btn.configure(
                fg_color=theme.SURFACE_ACTIVE, text_color=theme.ACCENT_CYAN, font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12, weight="bold")
            )

        self.breadcrumb_label.configure(text=f"Toolkit / {tool_name}")

        # === NEW: TAB ROUTING LOGIC ===
        
        # Clear existing view (destroy current widgets in workspace)
        for widget in self.workspace.winfo_children():
            widget.destroy()

        # Load the selected tab
        if tool_name == "ExifTool":
            tab = ExifToolTab(self.workspace)
            tab.pack(fill="both", expand=True, padx=20, pady=20)
        elif tool_name == "Stego Vault":
            tab = StegoVaultTab(self.workspace)
            tab.pack(fill="both", expand=True, padx=20, pady=20)
        elif tool_name == "Settings & Auth":
            tab = SettingsTab(self.workspace)
            tab.pack(fill="both", expand=True, padx=20, pady=20)
        elif tool_name == "Web Recon":
            tab = WebCheckTab(self.workspace)
            tab.pack(fill="both", expand=True, padx=20, pady=20)
        elif tool_name == "FFUF":
            tab = FFUFTab(self.workspace)
            tab.pack(fill="both", expand=True, padx=20, pady=20)
        elif tool_name == "Maigret":
            tab = MaigretTab(self.workspace)
            tab.pack(fill="both", expand=True, padx=20, pady=20)
        elif tool_name == "Holehe":
            tab = HoleheTab(self.workspace)
            tab.pack(fill="both", expand=True, padx=20, pady=20)
        elif tool_name == "Local RockYou":
            tab = PasswordsTab(self.workspace)
            tab.pack(fill="both", expand=True, padx=20, pady=20)
        elif tool_name == "HIBP Checker":
            tab = HIBPCheckerTab(self.workspace)
            tab.pack(fill="both", expand=True, padx=20, pady=20)
        elif tool_name == "Universal Brute-Forcer":
            tab = UniversalBruteForcerTab(self.workspace)
            tab.pack(fill="both", expand=True, padx=20, pady=20)
            # (Inside select_tool method)
        elif tool_name == "What is my IP":
            tab = OpsecTab(self.workspace)
            tab.pack(fill="both", expand=True, padx=20, pady=20)
        elif tool_name == "H8mail":
            tab = H8mailTab(self.workspace)
            tab.pack(fill="both", expand=True, padx=20, pady=20)
        elif tool_name == "Conversions":
            tab = ConversionsTab(self.workspace)
            tab.pack(fill="both", expand=True, padx=20, pady=20)
        else:
            # Fallback for tools we haven't built yet
            placeholder = ctk.CTkLabel(
                self.workspace,
                text=f"⚡ [{tool_name}] Interface Loaded\n\n(Connecting backend modules...)",
                font=ctk.CTkFont(family=theme.FONT_FAMILY, size=14),
                text_color=theme.TEXT_MUTED,
            )
            placeholder.place(relx=0.5, rely=0.5, anchor="center")