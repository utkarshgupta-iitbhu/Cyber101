"""
OPSEC & Digital Footprint Profiler.
Gathers local hardware network data and reflects public IP footprint and VPN status.
"""
import socket
import uuid
import platform
import requests

class OpsecProfiler:
    @staticmethod
    def get_local_identity():
        """Gathers local network data without relying on external servers."""
        data = {
            "os": platform.system() + " " + platform.release(),
            "hostname": socket.gethostname(),
            "local_ip": "Unknown",
            "mac_address": "Unknown"
        }
        
        # Get Local IP (using a dummy connection to bypass localhost resolution)
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.connect(("8.8.8.8", 80))
                data["local_ip"] = s.getsockname()[0]
        except Exception:
            data["local_ip"] = "127.0.0.1 (Offline)"

        # Get MAC Address safely formatted
        try:
            mac = uuid.getnode()
            data["mac_address"] = ':'.join(['{:02x}'.format((mac >> elements) & 0xff) for elements in range(0,8*6,8)][::-1]).upper()
        except Exception:
            pass
            
        return data

    @staticmethod
    def get_public_identity():
        """Reflects external IP, ISP, and Threat Intel via a free API."""
        try:
            # ipwho.is provides rich data including VPN/Proxy/Tor flags over HTTPS without API keys
            response = requests.get("https://ipwho.is/", timeout=10)
            if response.status_code == 200:
                return response.json()
            return {"error": f"API returned status {response.status_code}"}
        except requests.exceptions.RequestException as e:
            return {"error": f"Connection failed. Are you offline? ({str(e)})"}