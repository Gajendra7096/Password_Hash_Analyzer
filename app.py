"""
Password Hash Analyzer & Cracker
Educational cybersecurity tool with Tkinter GUI.
Main application entry point.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import os

from hash_generator import generate_all_hashes
from hash_checker import check_password, identify_algo
from dictionary_attack import DictionaryAttack
from password_strength import check_strength
from history import save_entry, load_history, list_history_files

# ─── Color Palette ───────────────────────────────────────────────
BG_DARK = "#0d1117"
BG_SIDEBAR = "#161b22"
BG_CARD = "#1c2333"
FG_WHITE = "#e6edf3"
FG_GRAY = "#8b949e"
ACCENT_CYAN = "#00d4ff"
ACCENT_GREEN = "#00ff88"
ACCENT_RED = "#ff3333"
ACCENT_ORANGE = "#ff8c00"
BTN_BG = "#21262d"
BTN_HOVER = "#30363d"
ENTRY_BG = "#0d1117"
ENTRY_FG = "#e6edf3"


# ─── Fonts ──────────────────────────────────────────────────────
FONT_TITLE = ("Consolas", 16, "bold")
FONT_HEADING = ("Consolas", 13, "bold")
FONT_BODY = ("Consolas", 11)
FONT_BTN = ("Consolas", 10, "bold")
FONT_MONO = ("Consolas", 10)


class PasswordHashAnalyzer:
    """Main application class."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Password Hash Analyzer & Cracker")
        self.root.geometry("1100x720")
        self.root.minsize(950, 620)
        self.root.configure(bg=BG_DARK)

        # State
        self.dict_attack = None
        self.attack_thread = None

        # Layout
        self._build_sidebar()
        self._build_content_area()
        self._show_frame("hash_generator")

    # ─── Sidebar ────────────────────────────────────────────────
    def _build_sidebar(self):
        """Build the dark sidebar with navigation buttons."""
        self.sidebar = tk.Frame(self.root, bg=BG_SIDEBAR, width=220)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)

        # App title / logo area
        title_frame = tk.Frame(self.sidebar, bg=BG_SIDEBAR)
        title_frame.pack(fill=tk.X, pady=(25, 20))

        tk.Label(
            title_frame, text="⚡ PASSWORD\n  HASH ANALYZER",
            font=FONT_TITLE, fg=ACCENT_CYAN, bg=BG_SIDEBAR, justify=tk.LEFT
        ).pack(padx=15)

        tk.Label(
            title_frame, text="Educational Security Tool",
            font=("Consolas", 8), fg=FG_GRAY, bg=BG_SIDEBAR, justify=tk.LEFT
        ).pack(padx=15, pady=(2, 0))

        # Separator
        sep = tk.Frame(self.sidebar, height=1, bg="#30363d")
        sep.pack(fill=tk.X, padx=15, pady=10)

        # Navigation buttons
        nav_items = [
            ("🔐  Generate Hash", "hash_generator"),
            ("✅  Hash Checker", "hash_checker"),
            ("💥  Dictionary Attack", "dictionary_attack"),
            ("📊  Strength Checker", "strength_checker"),
            ("📜  View History", "view_history"),
        ]

        self.nav_buttons = []
        for text, frame_name in nav_items:
            btn = tk.Button(
                self.sidebar, text=text, font=FONT_BTN,
                fg=FG_WHITE, bg=BG_SIDEBAR, activebackground=BTN_HOVER,
                activeforeground=ACCENT_CYAN, bd=0, anchor="w", padx=15, pady=10,
                cursor="hand2", command=lambda fn=frame_name: self._show_frame(fn)
            )
            btn.pack(fill=tk.X, padx=8, pady=2)
            self.nav_buttons.append(btn)

        # Separator before quit
        sep2 = tk.Frame(self.sidebar, height=1, bg="#30363d")
        sep2.pack(fill=tk.X, padx=15, pady=(30, 10))

        tk.Button(
            self.sidebar, text="✕  Exit", font=FONT_BTN,
            fg=ACCENT_RED, bg=BG_SIDEBAR, activebackground=BTN_HOVER,
            activeforeground=ACCENT_RED, bd=0, anchor="w", padx=15, pady=10,
            cursor="hand2", command=self.root.quit
        ).pack(fill=tk.X, padx=8)

    # ─── Content Area ───────────────────────────────────────────
    def _build_content_area(self):
        """Build the main content area that hosts all feature frames."""
        self.content = tk.Frame(self.root, bg=BG_DARK)
        self.content.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Container for all frames
        self.frames = {}
        self.frames["hash_generator"] = self._build_hash_generator()
        self.frames["hash_checker"] = self._build_hash_checker()
        self.frames["dictionary_attack"] = self._build_dictionary_attack()
        self.frames["strength_checker"] = self._build_strength_checker()
        self.frames["view_history"] = self._build_view_history()

        for f in self.frames.values():
            f.pack(fill=tk.BOTH, expand=True)
            f.pack_forget()

    def _show_frame(self, name: str):
        """Bring the requested frame to the front."""
        for f in self.frames.values():
            f.pack_forget()
        self.frames[name].pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Refresh history if showing that frame
        if name == "view_history":
            self._refresh_history()

    # ─── Helper: card frame ─────────────────────────────────────
    def _card(self, parent, **kwargs):
        """Return a styled card frame."""
        card = tk.Frame(parent, bg=BG_CARD, bd=0, highlightbackground="#30363d",
                        highlightthickness=1, **kwargs)
        return card

    def _entry(self, parent, **kwargs):
        """Return a styled entry widget."""
        e = tk.Entry(parent, font=FONT_BODY, bg=ENTRY_BG, fg=ENTRY_FG,
                     insertbackground=ACCENT_CYAN, bd=0, relief=tk.FLAT,
                     highlightbackground="#30363d", highlightthickness=1,
                     **kwargs)
        return e

    def _label(self, parent, text, **kwargs):
        """Return a styled label."""
        return tk.Label(parent, text=text, font=FONT_BODY, fg=FG_WHITE,
                        bg=BG_CARD, **kwargs)

    # ═══════════════════════════════════════════════════════════
    #  FEATURE 1: HASH GENERATOR
    # ═══════════════════════════════════════════════════════════
    def _build_hash_generator(self):
        frame = tk.Frame(self.content, bg=BG_DARK)

        # Title
        tk.Label(frame, text="🔐  Generate Hash", font=FONT_TITLE,
                 fg=ACCENT_CYAN, bg=BG_DARK).pack(anchor="w")

        tk.Label(frame, text="Enter a password to generate its MD5, SHA1, SHA256, and SHA512 hashes.",
                 font=FONT_BODY, fg=FG_GRAY, bg=BG_DARK).pack(anchor="w", pady=(2, 15))

        # Input area card
        card = self._card(frame)
        card.pack(fill=tk.X, pady=(0, 15))

        self._label(card, "Enter Password:").grid(row=0, column=0, sticky="w", padx=15, pady=(15, 5))
        self.gen_entry = self._entry(card, width=60, show="*")
        self.gen_entry.grid(row=1, column=0, padx=15, pady=(0, 15), sticky="ew")

        card.grid_columnconfigure(0, weight=1)

        btn_frame = tk.Frame(card, bg=BG_CARD)
        btn_frame.grid(row=2, column=0, padx=15, pady=(0, 15), sticky="w")

        tk.Button(
            btn_frame, text="Generate Hashes", font=FONT_BTN,
            fg=BG_DARK, bg=ACCENT_CYAN, activebackground="#00b8e6",
            activeforeground=BG_DARK, bd=0, padx=20, pady=8, cursor="hand2",
            command=self._gen_hashes
        ).pack(side=tk.LEFT)

        tk.Button(
            btn_frame, text="Clear", font=FONT_BTN,
            fg=FG_WHITE, bg=BTN_BG, activebackground=BTN_HOVER,
            activeforeground=FG_WHITE, bd=0, padx=20, pady=8, cursor="hand2",
            command=lambda: self.gen_entry.delete(0, tk.END)
        ).pack(side=tk.LEFT, padx=(10, 0))

        # Results card
        res_card = self._card(frame)
        res_card.pack(fill=tk.BOTH, expand=True)

        tk.Label(res_card, text="Generated Hashes", font=FONT_HEADING,
                 fg=ACCENT_GREEN, bg=BG_CARD).pack(anchor="w", padx=15, pady=(15, 5))

        self.gen_result = scrolledtext.ScrolledText(
            res_card, font=FONT_MONO, bg=BG_DARK, fg=FG_WHITE,
            insertbackground=ACCENT_CYAN, bd=0, wrap=tk.WORD,
            height=10, state=tk.DISABLED
        )
        self.gen_result.pack(fill=tk.BOTH, expand=True, padx=15, pady=(5, 15))

        return frame

    def _gen_hashes(self):
        password = self.gen_entry.get()
        if not password:
            messagebox.showwarning("Input Error", "Please enter a password.")
            return

        hashes = generate_all_hashes(password)
        output = []
        for algo, h in hashes.items():
            output.append(f"[{algo}]  {h}")

        self.gen_result.config(state=tk.NORMAL)
        self.gen_result.delete("1.0", tk.END)
        self.gen_result.insert("1.0", "\n".join(output))
        self.gen_result.config(state=tk.DISABLED)

        save_entry("Hash Generated", f"Password length {len(password)} — all hashes generated.")

    # ═══════════════════════════════════════════════════════════
    #  FEATURE 2: HASH CHECKER
    # ═══════════════════════════════════════════════════════════
    def _build_hash_checker(self):
        frame = tk.Frame(self.content, bg=BG_DARK)

        tk.Label(frame, text="✅  Hash Checker", font=FONT_TITLE,
                 fg=ACCENT_CYAN, bg=BG_DARK).pack(anchor="w")
        tk.Label(frame, text="Check if a password matches a given hash.",
                 font=FONT_BODY, fg=FG_GRAY, bg=BG_DARK).pack(anchor="w", pady=(2, 15))

        card = self._card(frame)
        card.pack(fill=tk.X)

        # Password
        self._label(card, "Password:").grid(row=0, column=0, sticky="w", padx=15, pady=(15, 5))
        self.chk_pass_entry = self._entry(card, width=60, show="*")
        self.chk_pass_entry.grid(row=1, column=0, padx=15, pady=(0, 10), sticky="ew")

        # Hash
        self._label(card, "Target Hash:").grid(row=2, column=0, sticky="w", padx=15, pady=(5, 5))
        self.chk_hash_entry = self._entry(card, width=60)
        self.chk_hash_entry.grid(row=3, column=0, padx=15, pady=(0, 10), sticky="ew")

        # Algorithm
        self._label(card, "Algorithm (or leave blank for auto-detect):").grid(
            row=4, column=0, sticky="w", padx=15, pady=(5, 5))
        self.chk_algo_entry = self._entry(card, width=30)
        self.chk_algo_entry.grid(row=5, column=0, padx=15, pady=(0, 10), sticky="w")
        self.chk_algo_entry.insert(0, "auto")
        # Override entry bg since this is pre-filled
        self.chk_algo_entry.config(fg=FG_GRAY)

        card.grid_columnconfigure(0, weight=1)

        # Buttons
        btn_frame = tk.Frame(card, bg=BG_CARD)
        btn_frame.grid(row=6, column=0, padx=15, pady=(5, 15), sticky="w")

        tk.Button(
            btn_frame, text="Check Hash", font=FONT_BTN,
            fg=BG_DARK, bg=ACCENT_CYAN, activebackground="#00b8e6",
            activeforeground=BG_DARK, bd=0, padx=20, pady=8, cursor="hand2",
            command=self._check_hash
        ).pack(side=tk.LEFT)

        tk.Button(
            btn_frame, text="Clear", font=FONT_BTN,
            fg=FG_WHITE, bg=BTN_BG, activebackground=BTN_HOVER,
            activeforeground=FG_WHITE, bd=0, padx=20, pady=8, cursor="hand2",
            command=self._clear_checker
        ).pack(side=tk.LEFT, padx=(10, 0))

        # Result label
        self.chk_result = tk.Label(
            card, text="", font=("Consolas", 14, "bold"),
            fg=FG_WHITE, bg=BG_CARD
        )
        self.chk_result.grid(row=7, column=0, padx=15, pady=(0, 15), sticky="w")

        return frame

    def _check_hash(self):
        password = self.chk_pass_entry.get()
        target_hash = self.chk_hash_entry.get()
        algo = self.chk_algo_entry.get().strip()

        if not password or not target_hash:
            messagebox.showwarning("Input Error", "Please enter both password and hash.")
            return

        if not algo:
            algo = "auto"

        try:
            match = check_password(password, target_hash, algo)
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            return

        if match:
            self.chk_result.config(text="✓  Password Matched!", fg=ACCENT_GREEN)
        else:
            self.chk_result.config(text="✗  Password Not Matched!", fg=ACCENT_RED)

        # Save to history
        algo_used = algo if algo.upper() != "AUTO" else identify_algo(target_hash)
        save_entry("Hash Checked", f"Algo: {algo_used} — {'Matched' if match else 'Not Matched'}")

    def _clear_checker(self):
        self.chk_pass_entry.delete(0, tk.END)
        self.chk_hash_entry.delete(0, tk.END)
        self.chk_algo_entry.delete(0, tk.END)
        self.chk_algo_entry.insert(0, "auto")
        self.chk_result.config(text="")

    # ═══════════════════════════════════════════════════════════
    #  FEATURE 3: DICTIONARY ATTACK
    # ═══════════════════════════════════════════════════════════
    def _build_dictionary_attack(self):
        frame = tk.Frame(self.content, bg=BG_DARK)

        tk.Label(frame, text="💥  Dictionary Attack (Educational)", font=FONT_TITLE,
                 fg=ACCENT_CYAN, bg=BG_DARK).pack(anchor="w")
        tk.Label(frame, text="Compare each word from a wordlist against a target hash.",
                 font=FONT_BODY, fg=FG_GRAY, bg=BG_DARK).pack(anchor="w", pady=(2, 15))

        card = self._card(frame)
        card.pack(fill=tk.X)

        # Wordlist selection
        self._label(card, "Wordlist File:").grid(row=0, column=0, sticky="w", padx=15, pady=(15, 5))
        wl_frame = tk.Frame(card, bg=BG_CARD)
        wl_frame.grid(row=1, column=0, padx=15, pady=(0, 10), sticky="ew")
        wl_frame.grid_columnconfigure(0, weight=1)

        self.dict_wordlist_var = tk.StringVar(value="No file selected")
        tk.Label(wl_frame, textvariable=self.dict_wordlist_var, font=FONT_BODY,
                 fg=FG_GRAY, bg=BG_CARD).pack(side=tk.LEFT, padx=(0, 10))

        tk.Button(
            wl_frame, text="Browse", font=FONT_BTN,
            fg=FG_WHITE, bg=BTN_BG, activebackground=BTN_HOVER,
            activeforeground=FG_WHITE, bd=0, padx=15, pady=5, cursor="hand2",
            command=self._browse_wordlist
        ).pack(side=tk.RIGHT)

        # Target hash
        self._label(card, "Target Hash:").grid(row=2, column=0, sticky="w", padx=15, pady=(5, 5))
        self.dict_hash_entry = self._entry(card, width=70)
        self.dict_hash_entry.grid(row=3, column=0, padx=15, pady=(0, 10), sticky="ew")

        # Algorithm
        self._label(card, "Algorithm (auto / MD5 / SHA1 / SHA256 / SHA512):").grid(
            row=4, column=0, sticky="w", padx=15, pady=(5, 5))
        self.dict_algo_entry = self._entry(card, width=30)
        self.dict_algo_entry.grid(row=5, column=0, padx=15, pady=(0, 10), sticky="w")
        self.dict_algo_entry.insert(0, "auto")

        card.grid_columnconfigure(0, weight=1)

        # Buttons
        btn_frame = tk.Frame(card, bg=BG_CARD)
        btn_frame.grid(row=6, column=0, padx=15, pady=(5, 15), sticky="w")

        self.dict_start_btn = tk.Button(
            btn_frame, text="▶  Start Attack", font=FONT_BTN,
            fg=BG_DARK, bg=ACCENT_GREEN, activebackground="#00cc6a",
            activeforeground=BG_DARK, bd=0, padx=20, pady=8, cursor="hand2",
            command=self._start_dict_attack
        )
        self.dict_start_btn.pack(side=tk.LEFT)

        self.dict_stop_btn = tk.Button(
            btn_frame, text="⏹  Stop", font=FONT_BTN,
            fg=FG_WHITE, bg=ACCENT_RED, activebackground="#cc0000",
            activeforeground=FG_WHITE, bd=0, padx=20, pady=8, cursor="hand2",
            state=tk.DISABLED, command=self._stop_dict_attack
        )
        self.dict_stop_btn.pack(side=tk.LEFT, padx=(10, 0))

        # Progress bar
        self.dict_progress = ttk.Progressbar(
            card, mode="determinate", length=500
        )
        self.dict_progress.grid(row=7, column=0, padx=15, pady=(5, 5), sticky="ew")

        self.dict_progress_label = tk.Label(
            card, text="Ready", font=FONT_BODY, fg=FG_GRAY, bg=BG_CARD
        )
        self.dict_progress_label.grid(row=8, column=0, padx=15, pady=(0, 10), sticky="w")

        # Result text area
        res_card = self._card(frame)
        res_card.pack(fill=tk.BOTH, expand=True, pady=(15, 0))

        tk.Label(res_card, text="Attack Results", font=FONT_HEADING,
                 fg=ACCENT_ORANGE, bg=BG_CARD).pack(anchor="w", padx=15, pady=(15, 5))

        self.dict_result = scrolledtext.ScrolledText(
            res_card, font=FONT_MONO, bg=BG_DARK, fg=FG_WHITE,
            insertbackground=ACCENT_CYAN, bd=0, wrap=tk.WORD,
            height=8, state=tk.NORMAL
        )
        self.dict_result.pack(fill=tk.BOTH, expand=True, padx=15, pady=(5, 15))

        return frame

    def _browse_wordlist(self):
        filename = filedialog.askopenfilename(
            title="Select Wordlist File",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filename:
            self.dict_wordlist_var.set(filename)

    def _start_dict_attack(self):
        wordlist = self.dict_wordlist_var.get()
        target_hash = self.dict_hash_entry.get()
        algo = self.dict_algo_entry.get().strip() or "auto"

        if wordlist == "No file selected" or not os.path.isfile(wordlist):
            messagebox.showwarning("Input Error", "Please select a valid wordlist file.")
            return
        if not target_hash:
            messagebox.showwarning("Input Error", "Please enter a target hash.")
            return

        # Disable start, enable stop
        self.dict_start_btn.config(state=tk.DISABLED)
        self.dict_stop_btn.config(state=tk.NORMAL)
        self.dict_result.delete("1.0", tk.END)
        self.dict_progress["value"] = 0
        self.dict_progress_label.config(text="Starting attack...")

        try:
            self.dict_attack = DictionaryAttack(
                wordlist_path=wordlist,
                target_hash=target_hash,
                algo=algo,
                on_progress=self._dict_progress_cb,
                on_result=self._dict_result_cb
            )
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            self.dict_start_btn.config(state=tk.NORMAL)
            self.dict_stop_btn.config(state=tk.DISABLED)
            return

        self.attack_thread = threading.Thread(target=self.dict_attack.run, daemon=True)
        self.attack_thread.start()

    def _stop_dict_attack(self):
        if self.dict_attack:
            self.dict_attack.stop()
            self.dict_progress_label.config(text="Stopped by user.")
        self.dict_start_btn.config(state=tk.NORMAL)
        self.dict_stop_btn.config(state=tk.DISABLED)

    def _dict_progress_cb(self, current, total):
        pct = int((current / total) * 100)
        self.dict_progress["value"] = pct
        self.dict_progress_label.config(text=f"Attempting... {current}/{total} ({pct}%)")

    def _dict_result_cb(self, found, password, attempts, elapsed):
        self.dict_start_btn.config(state=tk.NORMAL)
        self.dict_stop_btn.config(state=tk.DISABLED)

        if found:
            msg = (
                f"[✓] PASSWORD FOUND!\n\n"
                f"    Password: {password}\n"
                f"    Attempts: {attempts:,}\n"
                f"    Time:     {elapsed:.2f} seconds\n"
            )
            self.dict_progress_label.config(
                text=f"Found! Password: {password}  |  {attempts:,} attempts in {elapsed:.2f}s"
            )
            save_entry("Dictionary Attack",
                       f"SUCCESS — Password: {password}, Attempts: {attempts}, Time: {elapsed:.2f}s")
        else:
            if attempts == 0:
                msg = "[✗] Could not read wordlist or wordlist is empty."
                self.dict_progress_label.config(text="Wordlist error or empty.")
            else:
                msg = (
                    f"[✗] PASSWORD NOT FOUND\n\n"
                    f"    Attempts: {attempts:,}\n"
                    f"    Time:     {elapsed:.2f} seconds\n"
                )
                self.dict_progress_label.config(
                    text=f"Not found — {attempts:,} attempts in {elapsed:.2f}s"
                )
            save_entry("Dictionary Attack",
                       f"FAILED — Attempts: {attempts}, Time: {elapsed:.2f}s")

        self.dict_result.insert(tk.END, msg)
        self.dict_progress["value"] = 100

    # ═══════════════════════════════════════════════════════════
    #  FEATURE 4: STRENGTH CHECKER
    # ═══════════════════════════════════════════════════════════
    def _build_strength_checker(self):
        frame = tk.Frame(self.content, bg=BG_DARK)

        tk.Label(frame, text="📊  Password Strength Checker", font=FONT_TITLE,
                 fg=ACCENT_CYAN, bg=BG_DARK).pack(anchor="w")
        tk.Label(frame, text="Analyze how strong your password is.",
                 font=FONT_BODY, fg=FG_GRAY, bg=BG_DARK).pack(anchor="w", pady=(2, 15))

        card = self._card(frame)
        card.pack(fill=tk.X)

        self._label(card, "Enter Password:").grid(row=0, column=0, sticky="w", padx=15, pady=(15, 5))
        self.str_entry = self._entry(card, width=60, show="*")
        self.str_entry.grid(row=1, column=0, padx=15, pady=(0, 10), sticky="ew")

        card.grid_columnconfigure(0, weight=1)

        tk.Button(
            card, text="Check Strength", font=FONT_BTN,
            fg=BG_DARK, bg=ACCENT_CYAN, activebackground="#00b8e6",
            activeforeground=BG_DARK, bd=0, padx=20, pady=8, cursor="hand2",
            command=self._check_strength
        ).grid(row=2, column=0, padx=15, pady=(5, 15), sticky="w")

        # Results
        self.str_result_frame = self._card(frame)
        self.str_result_frame.pack(fill=tk.X, pady=(15, 0))
        self._build_str_result_grid()

        # Strength meter
        self.str_meter = tk.Canvas(
            self.str_result_frame, height=24, bg=BG_DARK, bd=0,
            highlightthickness=0
        )
        self.str_meter.pack(fill=tk.X, padx=15, pady=(5, 10))

        # Tips
        tk.Label(self.str_result_frame, text="Tips to Improve:", font=FONT_HEADING,
                 fg=ACCENT_ORANGE, bg=BG_CARD).pack(anchor="w", padx=15, pady=(5, 5))
        self.str_tips = tk.Label(
            self.str_result_frame, text="Enter a password to see tips.",
            font=FONT_BODY, fg=FG_GRAY, bg=BG_CARD, justify=tk.LEFT, anchor="w"
        )
        self.str_tips.pack(anchor="w", padx=15, pady=(0, 15))

        return frame

    def _build_str_result_grid(self):
        """Build the static grid of strength check criteria."""
        # Header
        hdr = tk.Frame(self.str_result_frame, bg=BG_CARD)
        hdr.pack(fill=tk.X, padx=15, pady=(15, 5))
        tk.Label(hdr, text="Criterion", font=("Consolas", 10, "bold"),
                 fg=FG_GRAY, bg=BG_CARD, width=20, anchor="w").pack(side=tk.LEFT)
        tk.Label(hdr, text="Status", font=("Consolas", 10, "bold"),
                 fg=FG_GRAY, bg=BG_CARD, width=10, anchor="w").pack(side=tk.LEFT)

        criteria = [
            ("Length (≥ 8 chars)", "str_len"),
            ("Uppercase Letters", "str_up"),
            ("Lowercase Letters", "str_low"),
            ("Numbers", "str_num"),
            ("Special Characters", "str_spec"),
        ]

        self.str_labels = {}
        for label_text, key in criteria:
            row = tk.Frame(self.str_result_frame, bg=BG_CARD)
            row.pack(fill=tk.X, padx=15, pady=1)
            tk.Label(row, text=label_text, font=("Consolas", 10),
                     fg=FG_WHITE, bg=BG_CARD, width=20, anchor="w").pack(side=tk.LEFT)
            lbl = tk.Label(row, text="✗", font=("Consolas", 10, "bold"),
                           fg=ACCENT_RED, bg=BG_CARD, width=10, anchor="w")
            lbl.pack(side=tk.LEFT)
            self.str_labels[key] = lbl

        # Score + Strength
        sep3 = tk.Frame(self.str_result_frame, height=1, bg="#30363d")
        sep3.pack(fill=tk.X, padx=15, pady=8)

        score_row = tk.Frame(self.str_result_frame, bg=BG_CARD)
        score_row.pack(fill=tk.X, padx=15, pady=2)
        tk.Label(score_row, text="Score:", font=("Consolas", 11, "bold"),
                 fg=FG_WHITE, bg=BG_CARD, width=20, anchor="w").pack(side=tk.LEFT)
        self.str_score_lbl = tk.Label(score_row, text="0 / 5", font=("Consolas", 11, "bold"),
                                      fg=FG_GRAY, bg=BG_CARD, anchor="w")
        self.str_score_lbl.pack(side=tk.LEFT)

        strength_row = tk.Frame(self.str_result_frame, bg=BG_CARD)
        strength_row.pack(fill=tk.X, padx=15, pady=(2, 10))
        tk.Label(strength_row, text="Strength:", font=("Consolas", 11, "bold"),
                 fg=FG_WHITE, bg=BG_CARD, width=20, anchor="w").pack(side=tk.LEFT)
        self.str_strength_lbl = tk.Label(strength_row, text="—", font=("Consolas", 12, "bold"),
                                         fg=FG_GRAY, bg=BG_CARD, anchor="w")
        self.str_strength_lbl.pack(side=tk.LEFT)

    def _check_strength(self):
        password = self.str_entry.get()
        if not password:
            messagebox.showwarning("Input Error", "Please enter a password.")
            return

        info = check_strength(password)

        # Update checkmarks
        checks = {
            "str_len": info["length"] >= 8,
            "str_up": info["has_upper"],
            "str_low": info["has_lower"],
            "str_num": info["has_digit"],
            "str_spec": info["has_special"],
        }
        for key, ok in checks.items():
            self.str_labels[key].config(
                text="✓" if ok else "✗",
                fg=ACCENT_GREEN if ok else ACCENT_RED
            )

        # Score
        self.str_score_lbl.config(text=f"{info['score']} / 5")

        # Strength with color
        strength = info["strength"]
        color = ACCENT_RED if strength == "Weak" else (ACCENT_ORANGE if strength == "Medium" else ACCENT_GREEN)
        self.str_strength_lbl.config(text=strength, fg=color)

        # Meter bar
        ratio = info["score"] / 5
        self.str_meter.delete("all")
        w = self.str_meter.winfo_width() or 400
        self.str_meter.create_rectangle(0, 0, w, 24, fill="#21262d", outline="")
        bar_w = int(w * ratio)
        bar_color = ACCENT_RED if strength == "Weak" else (ACCENT_ORANGE if strength == "Medium" else ACCENT_GREEN)
        self.str_meter.create_rectangle(0, 0, bar_w, 24, fill=bar_color, outline="")

        # Tips
        if info["feedback"]:
            self.str_tips.config(text="\n".join(f"  • {t}" for t in info["feedback"]), fg=FG_GRAY)
        else:
            self.str_tips.config(text="  Great password! It meets all criteria.", fg=ACCENT_GREEN)

        save_entry("Strength Check",
                   f"Score: {info['score']}/5, Strength: {strength}, Length: {info['length']}")

    # ═══════════════════════════════════════════════════════════
    #  FEATURE 5: VIEW HISTORY
    # ═══════════════════════════════════════════════════════════
    def _build_view_history(self):
        frame = tk.Frame(self.content, bg=BG_DARK)

        tk.Label(frame, text="📜  Analysis History", font=FONT_TITLE,
                 fg=ACCENT_CYAN, bg=BG_DARK).pack(anchor="w")
        tk.Label(frame, text="View previously saved analysis results.",
                 font=FONT_BODY, fg=FG_GRAY, bg=BG_DARK).pack(anchor="w", pady=(2, 15))

        # Controls
        ctrl_frame = tk.Frame(frame, bg=BG_DARK)
        ctrl_frame.pack(fill=tk.X)

        tk.Label(ctrl_frame, text="Select Month:", font=FONT_BODY,
                 fg=FG_WHITE, bg=BG_DARK).pack(side=tk.LEFT)

        self.hist_month_var = tk.StringVar()
        self.hist_month_combo = ttk.Combobox(
            ctrl_frame, textvariable=self.hist_month_var,
            font=("Consolas", 10), state="readonly", width=14
        )
        self.hist_month_combo.pack(side=tk.LEFT, padx=(8, 10))

        tk.Button(
            ctrl_frame, text="Refresh", font=FONT_BTN,
            fg=FG_WHITE, bg=BTN_BG, activebackground=BTN_HOVER,
            activeforeground=FG_WHITE, bd=0, padx=15, pady=6, cursor="hand2",
            command=self._refresh_history
        ).pack(side=tk.LEFT)

        # History text
        self.hist_text = scrolledtext.ScrolledText(
            frame, font=FONT_MONO, bg=BG_DARK, fg=FG_WHITE,
            insertbackground=ACCENT_CYAN, bd=0, wrap=tk.WORD,
            state=tk.DISABLED
        )
        self.hist_text.pack(fill=tk.BOTH, expand=True, pady=(15, 0))

        return frame

    def _refresh_history(self):
        """Load history content and populate month combo."""
        files = list_history_files()
        months = []
        for fname in files:
            # Extract YYYY-MM from filename history_YYYY-MM.txt
            parts = fname.replace("history_", "").replace(".txt", "")
            months.append(parts)

        if not months:
            self.hist_month_combo["values"] = []
            self.hist_month_var.set("")
            self._set_hist_text("No history files found. Perform some analyses first!")
            return

        self.hist_month_combo["values"] = months

        # Use selected month or latest
        selected = self.hist_month_var.get()
        if selected not in months:
            selected = months[-1]
            self.hist_month_var.set(selected)

        content = load_history(selected)
        self._set_hist_text(content)

    def _set_hist_text(self, text):
        self.hist_text.config(state=tk.NORMAL)
        self.hist_text.delete("1.0", tk.END)
        self.hist_text.insert("1.0", text)
        self.hist_text.config(state=tk.DISABLED)


# ─── Entry Point ─────────────────────────────────────────────
def main():
    root = tk.Tk()
    app = PasswordHashAnalyzer(root)
    root.mainloop()


if __name__ == "__main__":
    main()
