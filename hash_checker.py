"""
Hash Checker Module
Compares a plaintext password against a given hash to verify if they match.
Supports MD5, SHA1, SHA256, and SHA512.
"""

import hashlib


def _hash_algo(password: str, algo: str) -> str:
    """Hash password with the specified algorithm."""
    algo = algo.upper()
    if algo == "MD5":
        return hashlib.md5(password.encode()).hexdigest()
    elif algo == "SHA1":
        return hashlib.sha1(password.encode()).hexdigest()
    elif algo == "SHA256":
        return hashlib.sha256(password.encode()).hexdigest()
    elif algo == "SHA512":
        return hashlib.sha512(password.encode()).hexdigest()
    else:
        raise ValueError(f"Unsupported algorithm: {algo}")


def check_password(password: str, target_hash: str, algo: str) -> bool:
    """
    Return True if password matches target_hash under the given algorithm.
    Automatically detects algorithm if 'auto' is passed.
    """
    if algo.upper() == "AUTO":
        length = len(target_hash)
        if length == 32:
            algo = "MD5"
        elif length == 40:
            algo = "SHA1"
        elif length == 64:
            algo = "SHA256"
        elif length == 128:
            algo = "SHA512"
        else:
            raise ValueError("Cannot auto-detect algorithm from hash length")
    computed = _hash_algo(password, algo)
    return computed == target_hash.lower()


def identify_algo(target_hash: str) -> str:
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
    else:
        return "Unknown"


if __name__ == "__main__":
    pw = input("Enter password: ")
    h = input("Enter hash: ")
    algo = input("Algorithm (MD5/SHA1/SHA256/SHA512/auto): ").strip()
    match = check_password(pw, h, algo)
    print("Password Matched!" if match else "Password Not Matched!")
