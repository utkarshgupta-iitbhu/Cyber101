"""
Core Data Transformation & Hashing Engine.
Pure standard-library implementation for payload encoding, obfuscation, and hash calculation.
"""
import base64
import urllib.parse
import hashlib
import json
import codecs
from datetime import datetime, timezone


class ConversionEngine:
    @staticmethod
    def calculate_hashes(text: str) -> dict:
        """Calculates standard cryptographic and identity hashes for given input."""
        data = text.encode("utf-8")
        
        try:
            ntlm = hashlib.new("md4", text.encode("utf-16le")).hexdigest()
        except Exception:
            ntlm = "N/A"

        return {
            "MD5": hashlib.md5(data).hexdigest(),
            "SHA-1": hashlib.sha1(data).hexdigest(),
            "SHA-256": hashlib.sha256(data).hexdigest(),
            "NTLM": ntlm,
        }

    @staticmethod
    def transform(text: str, mode: str, action: str, extra_param: str = "") -> str:
        """
        Transforms text based on mode and action ('encode' or 'decode').
        extra_param: Used for Caesar cipher shift values.
        """
        if not text:
            return ""

        try:
            # Base64
            if mode == "Base64":
                if action == "encode":
                    return base64.b64encode(text.encode("utf-8")).decode("utf-8")
                return base64.b64decode(text.encode("utf-8")).decode("utf-8", errors="replace")

            # Hex String
            elif mode == "Hex":
                if action == "encode":
                    return text.encode("utf-8").hex()
                clean = text.replace(" ", "").replace("0x", "").replace("\\x", "")
                return bytes.fromhex(clean).decode("utf-8", errors="replace")

            # Standard URL Percent-Encoding
            elif mode == "URL Encoding":
                if action == "encode":
                    return urllib.parse.quote(text, safe="")
                return urllib.parse.unquote(text)

            # Full URL Encoding (All characters percent-encoded for WAF filter evasion)
            elif mode == "Full URL (Hex All)":
                if action == "encode":
                    return "".join(f"%{byte:02X}" for byte in text.encode("utf-8"))
                return urllib.parse.unquote(text)

            # ROT13 Obfuscation
            elif mode == "ROT13":
                return codecs.encode(text, "rot_13")

            # Caesar Substitution Cipher
            elif mode == "Caesar Cipher":
                shift = int(extra_param) if extra_param.lstrip("-").isdigit() else 3
                if action == "decode":
                    shift = -shift
                result = []
                for char in text:
                    if char.isalpha():
                        base = ord("A") if char.isupper() else ord("a")
                        result.append(chr((ord(char) - base + shift) % 26 + base))
                    else:
                        result.append(char)
                return "".join(result)

            # JSON Web Token (JWT) Inspector
            elif mode == "JWT Unpacker":
                parts = text.strip().split(".")
                if len(parts) < 2:
                    return "Error: Invalid JWT format (Must contain at least 2 dot-separated segments)."

                def pad_b64(val: str) -> str:
                    return val + "=" * (-len(val) % 4)

                header = json.loads(
                    base64.urlsafe_b64decode(pad_b64(parts[0])).decode("utf-8", errors="ignore")
                )
                payload = json.loads(
                    base64.urlsafe_b64decode(pad_b64(parts[1])).decode("utf-8", errors="ignore")
                )

                return json.dumps(
                    {
                        "HEADER": header,
                        "PAYLOAD": payload,
                        "SIGNATURE": parts[2] if len(parts) > 2 else "None",
                    },
                    indent=2,
                )

            # Unix Epoch Timestamps
            elif mode == "Unix Timestamp":
                clean_text = text.strip()
                if action == "encode":
                    dt = datetime.strptime(clean_text, "%Y-%m-%d %H:%M:%S")
                    return str(int(dt.replace(tzinfo=timezone.utc).timestamp()))
                
                ts = int(clean_text)
                return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

            return "Error: Unsupported Transformation Mode"

        except Exception as e:
            return f"Conversion Error: {str(e)}"