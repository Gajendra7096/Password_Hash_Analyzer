"""
Dictionary Attack Module (Educational)
Compares each word from a wordlist against a target hash.
Reports found password, time taken, and number of attempts.
Supports threading with a stop flag.
"""

import hashlib
import time
from typing import Optional


# Mapping from algorithm name to hashlib function
ALGO_MAP = {
    "MD5": hashlib.md5,
    "SHA1": hashlib.sha1,
    "SHA256": hashlib.sha256,
    "SHA512": hashlib.sha512,
}


def identify_algo(target_hash: str) -> Optional[str]:
    """Identify probable algorithm based on hash length."""
    length = len(target_hash)
    if length == 32:
        return "MD5"
    elif length == 40:
        return "SHA1"
    elif length == 64:
        return "SHA256"
    elif length == 128:
        return "SHA512"
    return None


class DictionaryAttack:
    """
    Performs a dictionary-based hash lookup.
    Callbacks: on_progress(current, total), on_result(found, password, attempts, elapsed)
    """

    def __init__(self, wordlist_path: str, target_hash: str, algo: str = "AUTO",
                 on_progress=None, on_result=None):
        self.wordlist_path = wordlist_path
        self.target_hash = target_hash.lower()
        self.algo = algo
        self.on_progress = on_progress
        self.on_result = on_result
        self._stop_flag = False

        # Auto-detect algorithm if needed
        if self.algo.upper() == "AUTO":
            detected = identify_algo(self.target_hash)
            if detected is None:
                raise ValueError("Cannot auto-detect algorithm from hash length")
            self.algo = detected

        if self.algo.upper() not in ALGO_MAP:
            raise ValueError(f"Unsupported algorithm: {self.algo}")

    def stop(self):
        """Signal the attack to stop."""
        self._stop_flag = True

    def run(self):
        """Execute the dictionary attack."""
        start_time = time.time()
        attempts = 0
        found_password = None
        hash_func = ALGO_MAP[self.algo.upper()]

        try:
            with open(self.wordlist_path, "r", encoding="utf-8", errors="ignore") as f:
                words = f.readlines()
        except FileNotFoundError:
            if self.on_result:
                self.on_result(False, None, 0, 0.0)
            return

        total = len(words)

        for idx, line in enumerate(words):
            if self._stop_flag:
                break

            word = line.strip()
            if not word:
                continue

            attempts += 1
            computed = hash_func(word.encode()).hexdigest()

            if computed == self.target_hash:
                found_password = word
                break

            # Report progress every 100 words or on last word
            if self.on_progress and (idx % 100 == 0 or idx == total - 1):
                self.on_progress(min(idx + 1, total), total)

        elapsed = time.time() - start_time

        if self.on_result:
            self.on_result(found_password is not None, found_password, attempts, elapsed)
