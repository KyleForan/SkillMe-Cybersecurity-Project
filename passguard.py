#!/usr/bin/env python3


from getpass import getpass
from pathlib import Path
import sys

ROOT_DIR = str(Path(__file__).resolve().parent)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from src import utils
from src.password_scorer import PasswordScores, StrengthScore

def generate_report(hash: str, scores_obj: dict[str, int | bool], strength: StrengthScore):
    scores = vars(scores_obj)

    print(
        f"\n=============================\n"
        + f"Password hash: {hash}\n"
        + f"Password Strength: {strength}\n"
        + f"=============================\n\n"
        + f"[#] Hints",
    )

    for name, score in {
        "Uppercase": scores["uppercase_score"],
        "Lowercase": scores["lowercase_score"],
        "Numeric": scores["digit_score"],
        "Special": scores["special_char_score"],
    }.items():
        print(
            f"[{ "✅" if score else "❌" }] {name} character{" not " if not score else " "}in password"
        )

    print("\n[!] Warnings")
    if scores["common_password"]:
        print("\033[91m[!] Password contains a common word\033[0m")
    if scores["year_check_score"]:
        print("\033[91m[!] Password contains a year\033[0m")
    if scores["repeating_char"]:
        print("\033[91m[!] Password contains repeating characters\033[0m")
    if scores["consecutive_pattern_score"]:
        print("\033[91m[!] Password contains consecutive characters\033[0m")
    if scores["keyboard_pattern_score"]:
        print("\033[91m[!] Password contains a keyboard pattern\033[0m")
    if scores["been_pwned"]:
        print(
            f"\033[91m[!] Password has been breached {scores["been_pwned"] * -1} times\033[0m"
        )

    print("\n[!] Entropy")
    print(f"[#] Estimated Entropy: {scores['entropy_score']} bits")
    print(
        f"[#] Estimated time to guess: {utils.format_time(pow(2, scores['entropy_score']-1) // 10_000_000_000)} at 10 billion guesses/sec"
    )
    print("[?] Time estimate is reduced by patterns and wordlists\n")

    length_hint_char = (
        "✅"
        if scores["length_score"] == 2
        else "🟨" if scores["length_score"] == 0 else "❌"
    )
    print(
        f"[{length_hint_char}] Current Password length: {len(usr_password)}, Recommended length is 16+ for strong passwords and 8+ minimum"
    )


def generate_json(
    hash: str, scores: PasswordScores, strength: StrengthScore
) -> dict[str, StrengthScore | dict[str, int | bool]]:
    return {"strength": strength, "scores": vars(scores)}


def main(
    usr_password: str, json: bool = False
) -> None | dict[str, StrengthScore | dict[str, int | bool]]:

    scores = PasswordScores(usr_password)

    total_score: int = scores.total_score()
    strength: StrengthScore = scores.strength_label()

    if json:
        return generate_json(utils.get_hash(usr_password), scores, strength)
    else:
        generate_report(utils.get_hash(usr_password), scores, strength)


if __name__ == "__main__":
    usr_password: str = getpass("Enter password to verify: ")
    print(main(usr_password))
