# 🛡️ Cyber 101 Toolkit

![Platform](https://img.shields.io/badge/Platform-Windows-1F2937?style=for-the-badge&logo=windows&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Interface](https://img.shields.io/badge/Interface-CustomTkinter-2C3E50?style=for-the-badge)
![Focus](https://img.shields.io/badge/Focus-Security%20%26%20Forensics-0F766E?style=for-the-badge)
![Use](https://img.shields.io/badge/Use-Authorized%20Testing%20Only-B91C1C?style=for-the-badge)

**Cyber 101 Toolkit** is a Windows desktop security-learning suite for reconnaissance, OSINT, password auditing, digital forensics, steganography, and data transformation.

It combines local Python engines, bundled command-line tools, public security services, wordlists, and a CustomTkinter interface into one practical security lab.

> ⚠️ Use this project only on systems, files, accounts, and identities you own or are explicitly authorized to assess.

---

## ✨ Features

- 🧭 Sidebar navigation grouped by workflow
- 🖥️ Modern CustomTkinter desktop interface
- 📟 Live terminal output and status indicators
- 🧵 Background workers for long-running tasks
- 🧰 Bundled FFUF and ExifTool support
- 🔐 Password exposure and offline password auditing
- 🕵️ Username and email OSINT tools
- 🖼️ Encrypted image steganography
- 🔄 Offline encoding, decoding, hashing, and JWT inspection
- 📁 Configurable report export directory
- 📦 Windows standalone release support

---

## 🧰 Tools

### 🌐 Recon and attack

**Web Recon**

Authorized web and DNS reconnaissance for domains and URLs:

- IP, HTTP status, response time, and page-link counts
- GeoIP and ISP lookup through `ipwho.is`
- WHOIS, DNS, SPF, and DMARC checks
- TLS certificate information
- Certificate Transparency subdomains through `crt.sh`
- Security headers, `security.txt`, and `robots.txt`
- Common TCP port checks

Private and loopback IPv4 targets are blocked. This tool makes active network requests.

**FFUF**

A GUI for directory and file discovery using the bundled FFUF binary. Enter a URL containing `FUZZ`, choose a wordlist, and optionally configure status-code filters and extensions.

```text
https://example.com/FUZZ
```

⚠️ FFUF is active web fuzzing. Use approved targets and conservative wordlists.

### 🕵️ Identity OSINT

**Maigret** searches usernames across supported websites and can create HTML reports.

**Holehe** checks supported account-recovery and signup endpoints for possible email-account associations. It supports registered-only output and CSV export.

**h8mail** supports email OSINT and breach workflows using a single target, a text file, or an optional local dump.

Results from OSINT tools can be incomplete or incorrect. A match is a lead, not proof of identity.

### 🔑 Passwords and secrets

**HIBP Checker** uses k-anonymity:

1. The password is hashed locally.
2. Only the first five SHA-1 characters are sent over HTTPS.
3. HIBP returns matching suffixes and counts.
4. The comparison is completed locally.

**Local RockYou** checks a password against `wordlists/master_rockyou.txt` and estimates strength using length, character variety, repeated characters, common sequences, and entropy.

**Universal Offline Brute-Forcer** tests the local wordlist against encrypted:

- ZIP files
- PDF files
- Microsoft Office files
- 7z archives

Unencrypted files are rejected. Use only for authorized file recovery.

### 🕵️ Forensics

**Stego Vault** encrypts a text message or file and embeds it into image LSB data.

- 🔒 Password-derived Fernet encryption
- 🧂 Random salt per encrypted payload
- 🧮 Capacity includes encryption overhead
- ✅ Corrupt payload-length validation
- 🖼️ PNG output and payload saving

Use lossless images. Resizing or recompression can destroy the hidden data.

**ExifTool** extracts metadata from images, PDFs, and documents, including GPS, author, software, timestamps, and device information.

### 🧪 Utilities

**Conversions** supports:

- Base64, Hex, URL encoding, and full UTF-8 percent encoding
- ROT13 and Caesar cipher
- JWT header and payload inspection
- Unix timestamps
- MD5, SHA-1, SHA-256, and NTLM-style hashes

JWT decoding does not verify signatures.

**What is my IP** displays local network details and public IP, ISP, approximate location, and VPN/proxy/Tor indicators through `ipwho.is`.

**Settings & Auth** configures the default report export directory. It does not provide user-login authentication.

---

## 🔗 How it works

```text
User input
    ↓
GUI tab validates input
    ↓
Core engine or AsyncCommandRunner
    ↓
Background work
    ↓
Tkinter event loop updates the interface
```

- `main.py` launches the application.
- `gui/` contains the main window, tabs, theme, and reusable components.
- `core/` contains reusable engines for tools, paths, configuration, steganography, and subprocesses.
- External commands use argument lists rather than shell command strings.
- The command preview is informational; it is separate from the executed command.

---

## 📂 GitHub source layout

Upload these project files and folders to the repository:

```text
Cyber101/
├── main.py
├── requirements.txt
├── bin/
│   ├── ffuf.exe
│   ├── exiftool.exe
│   └── exiftool_files/
├── core/
│   ├── config.py
│   ├── paths.py
│   ├── runner.py
│   ├── stego/
│   └── tools/
└── gui/
    ├── app.py
    ├── theme.py
    ├── components/
    └── tabs/
```

🚫 Do not commit a machine-specific `config.json` or personal reports in `exports/`.

The source application also expects `wordlists/` for Local RockYou, the offline brute-forcer, and the default FFUF wordlist. If wordlists are distributed separately, mention that clearly in the release notes.

---

## 📦 Standalone release ZIP

Create one ZIP with this structure:

```text
Cyber101-release/
├── Cyber101.exe
├── bin/
│   ├── ffuf.exe
│   ├── exiftool.exe
│   └── exiftool_files/
├── wordlists/
│   ├── commons.txt
│   └── master_rockyou.txt
└── exports/
```

Keep all folders beside `Cyber101.exe`. The application finds binaries and wordlists using paths relative to the executable.

`exports/` should start empty and is ready for generated reports. A `config.json` is not required; it is created automatically on first launch. The release folder must be writable.

---

## 🚀 Run from source

### Requirements

- Windows is the primary supported platform.
- Python 3.10 or newer
- Git, optional
- Network access for online lookup and OSINT features

### Install

```powershell
git clone https://github.com/your-username/cyber101-toolkit.git
cd cyber101-toolkit
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

If activation is blocked:

```powershell
.\.venv\Scripts\python.exe main.py
```

### Use the release

1. 📥 Extract the complete ZIP.
2. 📁 Keep `Cyber101.exe`, `bin/`, `wordlists/`, and `exports/` together.
3. ▶️ Start `Cyber101.exe`.
4. 🧭 Choose a tool from the sidebar.
5. 📖 Expand its information panel.
6. 🧪 Enter approved test data or targets.
7. 📟 Review the command preview and output.
8. 📄 Find reports in the configured export directory.

---

## ⚙️ Configuration

On first launch, the application creates a local `config.json` similar to:

```json
{
    "export_directory": "<application-folder>\\exports",
    "theme": "dark"
}
```

It is local application state and does not need to be uploaded to GitHub or included in the release ZIP. Deleting it is safe; the application recreates it with defaults.

---

## 📚 Wordlists

- `commons.txt`: smaller default FFUF list.
- `master_rockyou.txt`: large local corpus for password evaluation and offline file recovery.

The full `master_rockyou.txt` can be very large. Check GitHub size limits and redistribution requirements before publishing it. Never include private passwords or proprietary breach data.

---

## 🔐 Security and privacy

- 🌐 Web Recon, FFUF, Maigret, Holehe, h8mail, HIBP, and OPSEC features can contact external services or targets.
- 🧾 Reports, logs, and breach dumps may contain sensitive information.
- 🔑 Local RockYou and Stego Vault process their inputs locally.
- 🧅 HIBP receives only a five-character hash prefix, but the request still reveals that a prefix was queried.
- 🛡️ Recon results are observations, not automatic proof of vulnerabilities.
- ⚠️ No tool guarantees anonymity or complete results.

This is an educational toolkit, not a certified security product.

---

## ⚠️ Limitations

- Windows is the primary release target.
- Online services can rate-limit, change, or become unavailable.
- OSINT matches can be false positives.
- Password strength scores are heuristic.
- Wordlists cannot defeat strong random passwords by themselves.
- Stego data can be damaged by image processing.
- JWT inspection does not verify signatures.
- The standalone folder layout must remain intact.

---

## 🛠️ Build the executable

From an activated environment with dependencies installed:

```powershell
python -m pip install pyinstaller
pyinstaller --noconfirm --clean --onefile --windowed --name Cyber101 main.py
```

PyInstaller creates `dist/Cyber101.exe`. Assemble the final release manually:

```text
release/
├── Cyber101.exe
├── bin/
├── wordlists/
└── exports/
```

Before publishing, test the ZIP on a clean Windows machine:

- ✅ Launch the executable
- ✅ Open every sidebar tab
- ✅ Test conversions and steganography
- ✅ Confirm FFUF and ExifTool are found
- ✅ Confirm both wordlists are found
- ✅ Generate a test report
- ✅ Confirm `config.json` is created

---

## 🧱 Project structure

```text
main.py                         Entry point
requirements.txt                Python dependencies
bin/                            Bundled executables and ExifTool files
core/config.py                  Local configuration
core/paths.py                   Runtime-relative paths
core/runner.py                  Background subprocess runner
core/stego/                     Encryption and LSB steganography
core/tools/                     Recon, OSINT, password, and conversion engines
gui/app.py                      Main window and sidebar router
gui/components/                Reusable interface components
gui/tabs/                      Tool interfaces
wordlists/                      Local wordlists
exports/                        Generated reports
```

---

## ✅ Development checks

```powershell
python -m compileall -q .
python -c "import main; import gui.app; print('imports ok')"
```

For security-sensitive changes, test stego boundaries, incorrect passwords, corrupt headers, encrypted and unencrypted file formats, missing binaries, missing wordlists, cancellation, and report generation.

---

## 👨‍💻 Author

**Utkarsh Gupta**

Built for education, authorized security testing, and digital-forensics practice.
