"""
Advanced Web Reconnaissance Engine.
Gathers WHOIS, DNS, GeoIP, SSL, HTTP Headers, Open Ports, Crawl Rules, Subdomains, Security.txt, Email Security, and Linked Pages.
"""
import socket
import requests
import ssl
import whois
import dns.resolver
import ipaddress
import re
import time
from urllib.parse import urljoin, urlparse
import concurrent.futures

class WebReconEngine:
    def __init__(self, logger_callback):
        self.log = logger_callback
        self.common_ports = [21, 22, 23, 25, 53, 80, 110, 143, 443, 445, 3306, 3389, 8080, 8443]

    def clean_target(self, url: str) -> str:
        parsed = urlparse(url if url.startswith(("http://", "https://")) else "http://" + url)
        if not parsed.hostname:
            raise ValueError("Enter a valid domain or URL.")
        return parsed.hostname

    def _target_url(self, target: str, path: str = "") -> str:
        parsed = urlparse(target if target.startswith(("http://", "https://")) else "http://" + target)
        return f"{parsed.scheme}://{parsed.netloc}/{path.lstrip('/')}"

    def format_header(self, title: str):
        self.log(f"\n{'-'*50}\n 🔹 {title.upper()}\n{'-'*50}\n")

    def run_recon(self, target: str):
        domain = self.clean_target(target)
        self.log(f"[*] INITIATING ADVANCED RECONNAISSANCE: {domain}\n")
        
        ip_address = self._get_ip(domain)
        if not ip_address:
            return
        if ipaddress.ip_address(ip_address).is_private or ipaddress.ip_address(ip_address).is_loopback:
            self.log("[X] Private and loopback targets are blocked.\n")
            return

        # Core Infrastructure
        self._get_server_status_and_links(target, domain)
        self._get_geoip(ip_address)
        self._get_whois(domain)
        
        # DNS & Encryption
        self._get_dns(domain)
        self._get_email_security(domain)
        self._get_ssl(domain)
        self._get_subdomains(domain)
        
        # Web Application Layer
        self._get_http_headers(target, domain)
        self._get_security_txt(domain)
        self._get_robots(domain)
        self._scan_ports(ip_address)
        
        self.log("\n[SUCCESS] Reconnaissance cycle complete.\n")

    def _get_ip(self, domain):
        try:
            return socket.gethostbyname(domain)
        except socket.gaierror:
            self.log(f"[X] Failed to resolve {domain}. Is the domain valid?\n")
            return None

    def _get_server_status_and_links(self, target, domain):
        self.format_header("Server Status & Linked Pages")
        http_target = self._target_url(target)
        
        start_time = time.time()
        try:
            headers = {"User-Agent": "Mozilla/5.0"}
            res = requests.get(http_target, headers=headers, timeout=5, allow_redirects=False)
            latency = int((time.time() - start_time) * 1000)
            
            self.log("▸ Is Up?       : ✅ Online\n")
            self.log(f"▸ Response Time: {latency} ms\n")
            self.log(f"▸ Content Size : {len(res.content) / 1024:.2f} KB\n")
            
            # Simple fast regex to count href links
            links = re.findall(r'href=[\'"]?([^\'" >]+)', res.text)
            internal = []
            external = []
            for link in links:
                absolute = urljoin(http_target, link)
                hostname = urlparse(absolute).hostname
                if hostname and hostname.casefold() == domain.casefold():
                    internal.append(link)
                elif urlparse(absolute).scheme in ("http", "https"):
                    external.append(link)
            
            self.log(f"▸ Internal Links: {len(internal)}\n")
            self.log(f"▸ External Links: {len(external)}\n")
        except Exception as e:
            self.log("▸ Is Up?       : ❌ Offline or Unreachable\n")

    def _get_geoip(self, ip_address):
        self.format_header("Server Location")
        self.log(f"▸ IPv4 Address : {ip_address}\n")
        try:
            res = requests.get(f"https://ipwho.is/{ip_address}", timeout=5).json()
            if res.get("success") is True:
                location = res.get("region") or res.get("regionName") or "Unknown"
                connection = res.get("connection") or {}
                self.log(f"▸ Location     : {res.get('city')}, {location}, {res.get('country')}\n")
                self.log(f"▸ ISP / ASN    : {connection.get('isp')} / {connection.get('asn')}\n")
                self.log(f"▸ Timezone     : {res.get('timezone')}\n")
            else:
                self.log("▸ Location     : [Data Unavailable]\n")
        except Exception:
            self.log("▸ Location     : [API Timeout]\n")

    def _get_whois(self, domain):
        self.format_header("Domain Whois")
        try:
            w = whois.whois(domain)
            self.log(f"▸ Registrar    : {w.registrar}\n")
            creation = w.creation_date[0] if isinstance(w.creation_date, list) else w.creation_date
            expiry = w.expiration_date[0] if isinstance(w.expiration_date, list) else w.expiration_date
            self.log(f"▸ Created On   : {creation}\n")
            self.log(f"▸ Expires On   : {expiry}\n")
        except Exception:
            self.log("▸ Whois Data   : [Hidden or Unavailable]\n")

    def _get_dns(self, domain):
        self.format_header("DNS Records")
        records = ['A', 'AAAA', 'MX', 'TXT']
        found_any = False
        for record in records:
            try:
                answers = dns.resolver.resolve(domain, record)
                for rdata in answers:
                    self.log(f"▸ {record.ljust(4)} : {rdata.to_text()}\n")
                    found_any = True
            except Exception:
                pass
        if not found_any:
            self.log("▸ No public DNS records found.\n")

    def _get_email_security(self, domain):
        self.format_header("Mail Configuration & Anti-Spoofing")
        # 1. SPF Check
        try:
            answers = dns.resolver.resolve(domain, 'TXT')
            spf_record = next((rdata.to_text() for rdata in answers if "v=spf1" in rdata.to_text()), None)
            if spf_record:
                self.log(f"▸ SPF Configured: ✅ Yes\n    {spf_record}\n")
            else:
                self.log(f"▸ SPF Configured: ❌ No (Vulnerable to email spoofing)\n")
        except Exception:
            self.log(f"▸ SPF Configured: ❌ No\n")

        # 2. DMARC Check
        try:
            dmarc_domain = f"_dmarc.{domain}"
            answers = dns.resolver.resolve(dmarc_domain, 'TXT')
            dmarc_record = next((rdata.to_text() for rdata in answers if "v=DMARC1" in rdata.to_text()), None)
            if dmarc_record:
                self.log(f"▸ DMARC Policy  : ✅ Yes\n    {dmarc_record}\n")
            else:
                self.log(f"▸ DMARC Policy  : ❌ No\n")
        except Exception:
            self.log(f"▸ DMARC Policy  : ❌ No\n")

    def _get_ssl(self, domain):
        self.format_header("SSL Certificate")
        try:
            ctx = ssl.create_default_context()
            with ctx.wrap_socket(socket.socket(), server_hostname=domain) as s:
                s.settimeout(3.0)
                s.connect((domain, 443))
                cert = s.getpeercert()
                issuer = dict(x[0] for x in cert['issuer'])
                subject = dict(x[0] for x in cert['subject'])
                self.log(f"▸ Issued To    : {subject.get('commonName', 'Unknown')}\n")
                self.log(f"▸ Issued By    : {issuer.get('organizationName', 'Unknown')}\n")
                self.log(f"▸ Expires On   : {cert['notAfter']}\n")
        except Exception as e:
            self.log(f"▸ SSL Status   : [No valid SSL or Connection Refused] ({e})\n")

    def _get_subdomains(self, domain):
        self.format_header("Subdomain Explorer (crt.sh)")
        try:
            res = requests.get(f"https://crt.sh/?q=%.{domain}&output=json", timeout=10)
            if res.status_code == 200:
                data = res.json()
                subdomains = set()
                for entry in data:
                    names = entry.get("name_value", "").split("\n")
                    for name in names:
                        if name.endswith(domain) and not name.startswith("*"):
                            subdomains.add(name.lower().strip())
                
                if subdomains:
                    sorted_subs = sorted(list(subdomains))
                    for sub in sorted_subs[:15]:
                        self.log(f"▸ {sub}\n")
                    if len(sorted_subs) > 15:
                        self.log(f"▸ ... and {len(sorted_subs) - 15} more subdomains found.\n")
                else:
                    self.log("▸ No subdomains found in public logs.\n")
            else:
                self.log("▸ [!] crt.sh API unavailable/rate-limited.\n")
        except Exception:
            self.log("▸ [!] Failed to query Certificate Transparency logs.\n")

    def _get_http_headers(self, target, domain):
        self.format_header("HTTP Security & HSTS")
        http_target = self._target_url(target)
        try:
            headers = {"User-Agent": "Mozilla/5.0"}
            res = requests.get(http_target, headers=headers, timeout=5, allow_redirects=False)
            self.log(f"▸ Status Code  : {res.status_code}\n")
            
            info_headers = ['Server', 'X-Powered-By', 'X-Cache']
            for h in info_headers:
                if h in res.headers:
                    self.log(f"▸ {h.ljust(12)} : {res.headers[h]}\n")
                    
            sec_headers = ['Strict-Transport-Security', 'Content-Security-Policy', 'X-Frame-Options']
            for h in sec_headers:
                status = "✅ Present" if h in res.headers else "❌ Missing"
                self.log(f"▸ {h.ljust(25)} : {status}\n")
        except Exception:
            self.log("▸ [X] HTTP Request Failed.\n")

    def _get_security_txt(self, domain):
        self.format_header("RFC 9116 (Security.txt)")
        url = f"https://{domain}/.well-known/security.txt"
        try:
            res = requests.get(url, timeout=5, allow_redirects=False)
            if res.status_code == 200 and "Contact:" in res.text:
                self.log(f"▸ ✅ Present at /.well-known/security.txt\n")
                lines = [l for l in res.text.split('\n') if l.strip() and not l.startswith('#')]
                for line in lines[:4]:
                    self.log(f"    {line}\n")
            else:
                self.log("▸ ❌ Missing or Invalid\n")
        except Exception:
            self.log("▸ ❌ Connection Failed\n")

    def _get_robots(self, domain):
        self.format_header("Crawl Rules (Robots.txt)")
        try:
            res = requests.get(f"https://{domain}/robots.txt", timeout=3, allow_redirects=False)
            if res.status_code == 200:
                lines = res.text.split('\n')[:8] 
                for line in lines:
                    if line.strip():
                        self.log(f"▸ {line.strip()}\n")
                if len(res.text.split('\n')) > 8:
                    self.log("▸ ... [Truncated]\n")
            else:
                self.log("▸ No robots.txt found (404).\n")
        except Exception:
            self.log("▸ Failed to fetch robots.txt.\n")

    def _scan_ports(self, ip):
        self.format_header("Open Ports (Top 14)")
        open_ports = []
        def check_port(port):
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(0.5)
                if s.connect_ex((ip, port)) == 0:
                    return port
            return None

        with concurrent.futures.ThreadPoolExecutor(max_workers=14) as executor:
            results = executor.map(check_port, self.common_ports)
            for port in results:
                if port:
                    open_ports.append(str(port))
                    
        if open_ports:
            self.log(f"▸ Open Ports Detected: {', '.join(open_ports)}\n")
        else:
            self.log("▸ No open common ports detected (Firewall likely active).\n")