"""
Hash Generator Module
Generates MD5, SHA1, SHA256, SHA512 hashes from a plaintext password.
"""

import hashlib


def generate_md5(password: str) -> str:
    """Generate MD5 hash of the given password."""
    return hashlib.md5(password.encode()).hexdigest()


def generate_sha1(password: str) -> str:
    """Generate SHA1 hash of the given password."""
    return hashlib.sha1(password.encode()).hexdigest()


def generate_sha256(password: str) -> str:
    """Generate SHA256 hash of the given password."""
    return hashlib.sha256(password.encode()).hexdigest()


def generate_sha512(password: str) -> str:
    """Generate SHA512 hash of the given password."""
    return hashlib.sha512(password.encode()).hexdigest()


def generate_all_hashes(password: str) -> dict:
    """Return a dictionary of all supported hash types for the password."""
    return {
        "MD5": generate_md5(password),
        "SHA1": generate_sha1(password),
        "SHA256": generate_sha256(password),
        "SHA512": generate_sha512(password),
    }


if __name__ == "__main__":
    pw = input("Enter password: ")
    hashes = generate_all_hashes(pw)
    for algo, h in hashes.items():
        print(f"{algo}: {h}")
