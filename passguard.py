#!/usr/bin/env python3
from getpass import getpass


def has_upper(pw: str) -> bool:
    return any(c.isupper() for c in pw)


def has_lower(pw: str) -> bool:
    return any(c.islower() for c in pw)


def has_digits(pw: str) -> bool:
    return any(c.isdigit() for c in pw)


def has_special(pw: str) -> bool:
    return len(pw) != 0 and not pw.isalnum()


def check_length(pw: str) -> int:
    if len(pw) < 8:
        return -2
    if len(pw) < 16:
        return 0
    return 2


def check_list(pw: str, file_name: str):
    try:
        with open(file_name, "r") as file:
            if any(pw == line for line in file.read().splitlines(False) if line):
                return True
        return False
    except:
        print(f"\n\033[91m[!] Error loading password list: {file_name}\033[0m")
        return False


if __name__ == "__main__":
    usr_password: str = getpass("Enter password to verify: ")

    length_score: int = check_length(usr_password)

    uppercase_score: bool = has_upper(usr_password)
    lowercase_score: bool = has_lower(usr_password)
    digit_score: bool = has_digits(usr_password)
    special_char_score: bool = has_special(usr_password)

    common_password: bool = check_list(usr_password, "./password.txt")

    total_score: int = (
        length_score
        + uppercase_score
        + lowercase_score
        + special_char_score
        + digit_score
    )

    strength: str = (
        "Strong" if total_score == 6 else "Medium" if total_score > 2 else "Weak"
    )
    if length_score == -2 or common_password:
        strength = "Weak"

    print(
        f"\n=============================\n"
        + f"Password Strength: {strength}\n"
        + f"=============================\n\n"
        + f"[#] Hints",
    )

    if common_password:
        print("\n\033[91m[!] Password is too common try another\033[0m\n")

    for name, score in {
        "Uppercase": uppercase_score,
        "Lowercase": lowercase_score,
        "Numeric": digit_score,
        "Special": special_char_score,
    }.items():
        print(
            f"[{ "✅" if score else "❌" }] {name} character{" not " if not score else " "}in password"
        )

    print()

    length_hint_char = (
        "✅" if length_score == 2 else "🟨" if length_score == 0 else "❌"
    )
    print(
        f"[{length_hint_char}] Current Password length: {len(usr_password)}, Recommended length is 16+ for strong passwords and 8+ minimum"
    )
