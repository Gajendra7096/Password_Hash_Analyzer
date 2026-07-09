# Password Hash Analyzer & Cracker

An educational cybersecurity tool built with Python and Tkinter. This project demonstrates password hashing, hash verification, dictionary-based hash cracking, and password strength analysis in a professional dark-themed GUI.

**⚠️ IMPORTANT:** This tool is for **educational purposes and authorized security testing only.** Never use it against live systems or real user accounts without explicit permission.

---

## Features

| Feature | Description |
|---|---|
| **🔐 Generate Hash** | Enter a password to generate MD5, SHA1, SHA256, and SHA512 hashes |
| **✅ Hash Checker** | Verify if a password matches a given hash (auto-detects algorithm) |
| **💥 Dictionary Attack** | Compare wordlist entries against a target hash — with progress bar, start/stop, and timing stats |
| **📊 Strength Checker** | Analyze password strength based on length, uppercase, lowercase, digits, and special characters |
| **📜 View History** | Save and browse past analysis results organized by month |

---

## Installation

### Prerequisites

- Python 3.7 or higher
- Tkinter (usually included with Python on most systems)

### Linux (Debian/Ubuntu/Kali)

```bash
sudo apt update
sudo apt install python3 python3-tk
```

### macOS

Tkinter is included with the Python installer from [python.org](https://www.python.org/).

### Windows

Tkinter is included with Python on Windows by default.

### Clone and Run

```bash
git clone https://github.com/yourusername/Password_Hash_Analyzer.git
cd Password_Hash_Analyzer
python3 app.py
```

No external Python packages are required — everything uses the standard library.

---

## Usage

1. **Generate Hash** — Type a password, click "Generate Hashes", and view all four hash formats.
2. **Hash Checker** — Enter a password and a hash. Leave algorithm as "auto" for automatic detection.
3. **Dictionary Attack** — Browse to select a `.txt` wordlist, enter a target hash, choose algorithm (or auto), and click "Start Attack". Use "Stop" to halt at any time.
4. **Strength Checker** — Enter a password to see a visual breakdown of its strength criteria and a meter bar.
5. **View History** — All analyses are saved automatically. Select a month from the dropdown to review past results.

---

## Project Structure

```
Password_Hash_Analyzer/
├── app.py                  # Main GUI application (Tkinter)
├── hash_generator.py       # MD5, SHA1, SHA256, SHA512 generation
├── hash_checker.py         # Password vs hash verification
├── dictionary_attack.py    # Wordlist-based hash lookup engine
├── password_strength.py    # Strength analysis logic
├── history.py              # Save/load analysis history
├── wordlists/              # Place your .txt wordlist files here
├── history/                # Auto-generated analysis logs
├── README.md               # This file
└── requirements.txt        # Dependency reference (stdlib only)
```

---

## Screenshots

| Feature | Preview |
|---|---|
| Hash Generator | *Dark themed input with scrollable hash output* |
| Dictionary Attack | *Progress bar, start/stop controls, result panel* |
| Strength Checker | *Checkmark grid with meter bar and improvement tips* |

*(Add screenshots to the repository for a complete README)*

---

## Creating a Sample Wordlist

The `wordlists/` directory is ready for your `.txt` wordlist files. For testing, create a small sample:

```bash
echo -e "password\n123456\nadmin\nletmein\nqwerty" > wordlists/sample.txt
```

**Never use real or breached password lists for unauthorized purposes.**

---

## Disclaimer

This software is provided **for educational purposes only**. The authors are not responsible for any misuse or damage caused by this program. Users are solely responsible for complying with all applicable local, state, national, and international laws.

By using this software, you agree that:
- You will only use it on systems you own or have explicit permission to test.
- You will not use it to violate any laws or breach any security.
- The authors assume no liability and are not responsible for any misuse.

---

## License

MIT License — see the [LICENSE](LICENSE) file for details.
