"""
Lightweight AES Stego Vault GUI Tab.
Optimized for UX: Collapsed headers and Enter-key bindings.
"""
import customtkinter as ctk
from tkinter import filedialog
import os
from pathlib import Path
import threading
from PIL import Image

from gui import theme
from gui.components.info_header import Info101Header
from gui.components.terminal_output import CyberTerminal
from core.stego.crypto_engine import CryptoEngine
from core.stego.stego_engine import StegoEngine


class StegoVaultTab(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        
        self.crypto = CryptoEngine()
        self.stego = StegoEngine()
        self.extracted_file_bytes = None
        self.cover_capacity_bytes = 0
        
        # 1. Educational Header
        self.info_header = Info101Header(
            self,
            tool_name="Stego Vault",
            concept="Encrypts the payload with a password-derived Fernet key and conceals the ciphertext inside the Least Significant Bits (LSB) of a lossless image.",
            why_use="Steganography can conceal data inside an image for authorized lab work and controlled data exchange; it is not a replacement for access control or encryption.",
            pro_tip="Always use lossless formats (.png). Uploading the image to social media or chat apps applies compression that will permanently destroy the hidden LSB payload."
        )
        self.info_header.pack(fill="x", pady=(0, 10))

        # 2. Main Tab View
        self.tabs = ctk.CTkTabview(
            self, 
            fg_color=theme.SURFACE_CARD, 
            segmented_button_selected_color=theme.SURFACE_ACTIVE,
            segmented_button_selected_hover_color=theme.SURFACE_HOVER,
            segmented_button_unselected_color=theme.BG_DARK,
            text_color=theme.TEXT_PRIMARY
        )
        self.tabs.pack(fill="x", pady=(0, 10), padx=2)
        
        self.tab_encode = self.tabs.add("🔒 Encode (Hide Data)")
        self.tab_decode = self.tabs.add("🔓 Decode (Extract Data)")
        
        self._setup_encode_tab()
        self._setup_decode_tab()

        # 3. Terminal Output
        self.terminal = CyberTerminal(self, title="Stego Engine Logs")
        self.terminal.pack(fill="both", expand=True, padx=2, pady=(0, 2))

    def _setup_encode_tab(self):
        self.tab_encode.columnconfigure(1, weight=1)

        ctk.CTkLabel(self.tab_encode, text="Carrier Image (.png):", font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12, weight="bold"), text_color=theme.TEXT_PRIMARY).grid(row=0, column=0, sticky="w", padx=10, pady=(10, 5))
        self.image_entry = ctk.CTkEntry(self.tab_encode, font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12), text_color=theme.TEXT_SECONDARY)
        self.image_entry.grid(row=0, column=1, sticky="ew", padx=10, pady=(10, 5))
        ctk.CTkButton(self.tab_encode, text="Browse", width=70, fg_color=theme.SURFACE_HOVER, hover_color=theme.SURFACE_ACTIVE, command=self.analyze_carrier).grid(row=0, column=2, padx=10, pady=(10, 5))

        self.capacity_lbl = ctk.CTkLabel(self.tab_encode, text="Capacity: Waiting for image...", font=ctk.CTkFont(family=theme.FONT_MONO, size=11), text_color=theme.TEXT_MUTED)
        self.capacity_lbl.grid(row=1, column=1, sticky="w", padx=10, pady=(0, 10))

        self.payload_type = ctk.StringVar(value="Text Message")
        self.payload_selector = ctk.CTkSegmentedButton(
            self.tab_encode, values=["Text Message", "Secret File"], variable=self.payload_type, command=self.toggle_payload_ui, selected_color=theme.SURFACE_ACTIVE, unselected_color=theme.BG_DARK
        )
        self.payload_selector.grid(row=2, column=0, columnspan=3, sticky="ew", padx=10, pady=(5, 10))

        self.payload_container = ctk.CTkFrame(self.tab_encode, fg_color="transparent")
        self.payload_container.grid(row=3, column=0, columnspan=3, sticky="ew", padx=10, pady=5)
        self.payload_container.columnconfigure(0, weight=1)

        self.text_payload = ctk.CTkTextbox(self.payload_container, height=60, font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12))
        self.text_payload.grid(row=0, column=0, sticky="ew")

        self.file_payload_frame = ctk.CTkFrame(self.payload_container, fg_color="transparent")
        self.file_payload_entry = ctk.CTkEntry(self.file_payload_frame, font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12), placeholder_text="Select a file to hide...")
        self.file_payload_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkButton(self.file_payload_frame, text="Browse", width=70, fg_color=theme.SURFACE_HOVER, hover_color=theme.SURFACE_ACTIVE, command=lambda: self.browse_file(self.file_payload_entry, [("All Files", "*.*")])).pack(side="right")

        ctk.CTkLabel(self.tab_encode, text="Vault Password:", font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12, weight="bold"), text_color=theme.TEXT_PRIMARY).grid(row=4, column=0, sticky="w", padx=10, pady=10)
        
        self.password_encode = ctk.CTkEntry(self.tab_encode, font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12), text_color=theme.ACCENT_CYAN, show="*")
        self.password_encode.grid(row=4, column=1, sticky="ew", padx=10, pady=10)
        self.password_encode.bind("<Return>", lambda _event: self.execute_encode())
        

        self.btn_encode = ctk.CTkButton(self.tab_encode, text="Encrypt & Hide", font=ctk.CTkFont(weight="bold"), fg_color=theme.ACCENT_CYAN_DIM, hover_color=theme.ACCENT_CYAN, command=self.execute_encode)
        self.btn_encode.grid(row=4, column=2, padx=10, pady=10)

    def _setup_decode_tab(self):
        self.tab_decode.columnconfigure(1, weight=1)

        ctk.CTkLabel(self.tab_decode, text="Stego Image (.png):", font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12, weight="bold"), text_color=theme.TEXT_PRIMARY).grid(row=0, column=0, sticky="w", padx=10, pady=10)
        self.stego_entry = ctk.CTkEntry(self.tab_decode, font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12), text_color=theme.TEXT_SECONDARY)
        self.stego_entry.grid(row=0, column=1, sticky="ew", padx=10, pady=10)
        ctk.CTkButton(self.tab_decode, text="Browse", width=70, fg_color=theme.SURFACE_HOVER, hover_color=theme.SURFACE_ACTIVE, command=lambda: self.browse_file(self.stego_entry, [("PNG Images", "*.png")])).grid(row=0, column=2, padx=10, pady=10)

        ctk.CTkLabel(self.tab_decode, text="Vault Password:", font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12, weight="bold"), text_color=theme.TEXT_PRIMARY).grid(row=1, column=0, sticky="w", padx=10, pady=10)
        
        self.password_decode = ctk.CTkEntry(self.tab_decode, font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12), text_color=theme.ACCENT_CYAN, show="*")
        self.password_decode.grid(row=1, column=1, sticky="ew", padx=10, pady=10)
        self.password_decode.bind("<Return>", lambda _event: self.execute_decode())
        

        self.btn_decode = ctk.CTkButton(self.tab_decode, text="Extract & Decrypt", font=ctk.CTkFont(weight="bold"), fg_color=theme.ACCENT_CYAN_DIM, hover_color=theme.ACCENT_CYAN, command=self.execute_decode)
        self.btn_decode.grid(row=1, column=2, padx=10, pady=10)

        self.btn_save = ctk.CTkButton(self.tab_decode, text="Save Extracted File", font=ctk.CTkFont(weight="bold"), fg_color=theme.ACCENT_GREEN, hover_color="#2ecc71", command=self.save_extracted)
        self.btn_save.grid(row=2, column=2, padx=10, pady=5)
        self.btn_save.grid_remove() 

    def toggle_payload_ui(self, choice):
        if choice == "Text Message":
            self.file_payload_frame.grid_forget()
            self.text_payload.grid(row=0, column=0, sticky="ew")
        else:
            self.text_payload.grid_forget()
            self.file_payload_frame.grid(row=0, column=0, sticky="ew")

    def browse_file(self, entry_widget, filetypes):
        filepath = filedialog.askopenfilename(title="Select File", filetypes=filetypes)
        if filepath:
            entry_widget.delete(0, "end")
            entry_widget.insert(0, filepath)

    def analyze_carrier(self):
        filepath = filedialog.askopenfilename(title="Select Carrier Image", filetypes=[("PNG/BMP Images", "*.png *.bmp")])
        if filepath:
            self.image_entry.delete(0, "end")
            self.image_entry.insert(0, filepath)
            try:
                img = Image.open(filepath)
                raw_capacity = self.stego.max_payload_bytes(filepath)
                self.cover_capacity_bytes = self._max_plaintext_size(raw_capacity)
                self.capacity_lbl.configure(text=f"Resolution: {img.size[0]}x{img.size[1]} | Max Plaintext: {self.cover_capacity_bytes:,} Bytes", text_color=theme.ACCENT_GREEN)
            except Exception:
                self.capacity_lbl.configure(text=f"Error reading image format.", text_color=theme.ACCENT_RED)

    def execute_encode(self):
        image_path = self.image_entry.get().strip()
        password = self.password_encode.get()
        payload_type = self.payload_type.get()

        if not image_path or not password:
            self.terminal.write("[!] Carrier image and Password are required.\n", "stderr")
            return

        if payload_type == "Text Message":
            secret_data = self.text_payload.get("1.0", "end-1c").encode('utf-8')
            if not secret_data:
                self.terminal.write("[!] Text message cannot be empty.\n", "stderr")
                return
        else:
            file_path = self.file_payload_entry.get().strip()
            if not file_path or not os.path.exists(file_path):
                self.terminal.write("[!] Invalid secret file path.\n", "stderr")
                return
            with open(file_path, "rb") as f:
                secret_data = f.read()

        if len(secret_data) > self.cover_capacity_bytes:
            self.terminal.write(f"[!] OVERFLOW: Payload ({len(secret_data)} bytes) exceeds capacity ({self.cover_capacity_bytes} bytes).\n", "stderr")
            return

        self.btn_encode.configure(state="disabled")
        self.terminal.clear()
        self.terminal.set_status("RUNNING", theme.ACCENT_AMBER)
        threading.Thread(target=self._encode_thread, args=(image_path, secret_data, password), daemon=True).start()

    def _encode_thread(self, image_path, secret_data, password):
        try:
            self.terminal.write(f"[*] Payload loaded: {len(secret_data)} bytes.\n")
            encrypted_data = self.crypto.encrypt_data(secret_data, password)
            self.terminal.write(f"[+] Encryption successful. (Ciphertext: {len(encrypted_data)} bytes).\n")
            self.terminal.write(f"[*] Shuffling pixels and embedding LSB data...\n")
            
            source_path = Path(image_path)
            output_path = str(source_path.with_name(f"{source_path.stem}_stego.png"))
            if os.path.abspath(output_path) == os.path.abspath(image_path):
                raise ValueError("Choose a different output image name.")
            self.stego.encode(image_path, encrypted_data, output_path, password)
            
            self.terminal.write(f"\n[SUCCESS] Vault locked. Saved as: {output_path}\n")
            self.terminal.set_status("FINISHED", theme.ACCENT_GREEN)
        except Exception as e:
            self.terminal.write(f"\n[X] ERROR: {str(e)}\n", "stderr")
            self.terminal.set_status("ERROR", theme.ACCENT_RED)
        finally:
            self.after(0, lambda: self.btn_encode.configure(state="normal"))

    def execute_decode(self):
        image_path = self.stego_entry.get().strip()
        password = self.password_decode.get()

        if not image_path or not password:
            self.terminal.write("[!] Stego image and Password are required.\n", "stderr")
            return

        self.btn_decode.configure(state="disabled")
        self.btn_save.grid_remove()
        self.terminal.clear()
        self.terminal.set_status("RUNNING", theme.ACCENT_AMBER)
        threading.Thread(target=self._decode_thread, args=(image_path, password), daemon=True).start()

    def _decode_thread(self, image_path, password):
        try:
            self.terminal.write(f"[*] Analyzing target image...\n[*] Extracting LSB stream...\n")
            extracted_data = self.stego.decode(image_path, password)
            self.terminal.write(f"[+] Raw data extracted ({len(extracted_data)} bytes). Attempting decryption...\n")
            
            decrypted_bytes = self.crypto.decrypt_data(extracted_data, password)
            self.terminal.write("\n[SUCCESS] Decryption successful.\n")
            
            # ALWAYS store the bytes so the user can save them as a file
            self.extracted_file_bytes = decrypted_bytes
            
            try:
                # Try to preview it as text
                text_msg = decrypted_bytes.decode('utf-8')
                
                # Truncate if it's a massive text file so we don't freeze the GUI
                if len(text_msg) > 3000:
                    display_text = text_msg[:3000] + "\n\n... [DATA TRUNCATED: 3000+ CHARACTERS] ..."
                else:
                    display_text = text_msg
                    
                self.terminal.write(f"\n--- PREVIEW ---\n{display_text}\n----------------------\n")
            except UnicodeDecodeError:
                self.terminal.write("\n[!] Payload is a binary file (not readable text).\n")

            # ALWAYS show the save button
            self.terminal.write("[!] Click 'Save Extracted File' to save the payload to your disk.\n")
            self.terminal.set_status("FINISHED", theme.ACCENT_GREEN)
            self.after(0, self.btn_save.grid)

        except Exception as e:
            self.terminal.write(f"\n[X] ERROR: {str(e)}\n", "stderr")
            self.terminal.set_status("ERROR", theme.ACCENT_RED)
        finally:
            self.after(0, lambda: self.btn_decode.configure(state="normal"))
            
    def save_extracted(self):
        if not self.extracted_file_bytes:
            return
        path = filedialog.asksaveasfilename(title="Save Secret File As...")
        if path:
            with open(path, "wb") as f:
                f.write(self.extracted_file_bytes)
            self.terminal.write(f"\n[+] Saved successfully to: {path}\n")
            self.btn_save.grid_remove()

    def _max_plaintext_size(self, raw_capacity: int) -> int:
        low, high = 0, raw_capacity
        while low < high:
            midpoint = (low + high + 1) // 2
            if self.crypto.encrypted_size(midpoint) <= raw_capacity:
                low = midpoint
            else:
                high = midpoint - 1
        return low