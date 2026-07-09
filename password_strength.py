"""
Password Strength Checker Module
Analyzes a password and rates its strength as Weak, Medium, or Strong.
"""

import re


def check_strength(password: str) -> dict:
    """
    Analyze password strength and return a dictionary containing:
    - length: int
    - has_upper: bool
    - has_lower: bool
    - has_digit: bool
    - has_special: bool
    - score: int (0-5)
    - strength: str (Weak / Medium / Strong)
    - feedback: list of strings
    """
    result = {
        "length": len(password),
        "has_upper": bool(re.search(r"[A-Z]", password)),
        "has_lower": bool(re.search(r"[a-z]", password)),
        "has_digit": bool(re.search(r"\d", password)),
        "has_special": bool(re.search(r"[!@#$%^&*()_\-+=\[\]{}|;:',.<>?/~`]", password)),
        "score": 0,
        "strength": "Weak",
        "feedback": [],
    }

    # Scoring: +1 for each criterion met
    score = 0
    if len(password) >= 8:
        score += 1
    if len(password) >= 12:
        score += 1  # Bonus for longer passwords
    if result["has_upper"]:
        score += 1
    if result["has_lower"]:
        score += 1
    if result["has_digit"]:
        score += 1
    if result["has_special"]:
        score += 1

    # Cap at 5 for display
    result["score"] = min(score, 5)

    # Determine strength label
    if result["score"] <= 2:
        result["strength"] = "Weak"
    elif result["score"] <= 4:
        result["strength"] = "Medium"
    else:
        result["strength"] = "Strong"

    # Generate feedback
    if len(password) < 8:
        result["feedback"].append("Password should be at least 8 characters long.")
    if not result["has_upper"]:
        result["feedback"].append("Add uppercase letters.")
    if not result["has_lower"]:
        result["feedback"].append("Add lowercase letters.")
    if not result["has_digit"]:
        result["feedback"].append("Add numbers.")
    if not result["has_special"]:
        result["feedback"].append("Add special characters.")

    return result


if __name__ == "__main__":
    pw = input("Enter password to check: ")
    info = check_strength(pw)
    print(f"Length: {info['length']}")
    print(f"Uppercase: {info['has_upper']}")
    print(f"Lowercase: {info['has_lower']}")
    print(f"Digit: {info['has_digit']}")
    print(f"Special: {info['has_special']}")
    print(f"Score: {info['score']}/5")
    print(f"Strength: {info['strength']}")
    if info["feedback"]:
        print("Tips:")
        for tip in info["feedback"]:
            print(f"  - {tip}")
