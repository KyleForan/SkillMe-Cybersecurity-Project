#!/usr/bin/env python3

from getpass import getpass
from hashlib import sha1
from typing import Literal
from pathlib import Path
import json, math, re, requests, tempfile

type StrengthScore = Literal["Weak", "Medium", "Strong"]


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


def repeating_pattern(pw: str) -> bool:
    return re.search(r"(.)\1{2}", pw) is not None


def consecutive_pattern(pw: str) -> bool:
    for i in range(len(pw) - 2):
        n1, n2, n3 = [ord(el.lower()) for el in pw[i : i + 3]]
        if (n1 + 1 == n2 and n2 + 1 == n3) or (n3 + 1 == n2 and n2 + 1 == n1):
            return True
    return False


def year_check(pw: str) -> bool:
    # Checks for years between 1950 -> 2050
    matches = re.findall(r"(?=(\d{4}))", pw)
    if matches:
        return any(1950 <= int(match) <= 2050 for match in matches)
    return False


def entropy_entropy(pw_len: int, scores: dict[str, int | bool]):
    # Assumes ascii only
    poolsize = 0
    if scores["lowercase_score"]:
        poolsize += 26
    if scores["uppercase_score"]:
        poolsize += 26
    if scores["digit_score"]:
        poolsize += 10
    if scores["special_char_score"]:
        poolsize += 32

    return int(pw_len * math.log2(poolsize))


def keyboard_pattern(pw: str) -> bool:
    keyboard_string_map = "`1234567890-=qwertyuiop[]\\asdfghjkl;'zxcvbnm,./"

    for i in range(len(pw) - 2):
        sub = pw[i : i + 3]
        if sub.lower() in keyboard_string_map:
            return True

    return False


def check_list(pw: str, file_name: str):
    try:
        with open(file_name, "r") as file:
            if any(
                line in pw.lower()
                for line in file.read().splitlines(False)
                if len(line) >= 3
            ):
                return True
        return False
    except:
        print(f"\n\033[91m[!] Error loading password list: {file_name}\033[0m")
        return False


def format_time(seconds: int) -> str:

    years, rem = divmod(seconds, 60 * 60 * 24 * 31 * 12)
    months, rem = divmod(rem, 60 * 60 * 24 * 31)
    days, rem = divmod(rem, 60 * 60 * 24)
    hours, rem = divmod(rem, 60 * 60)
    minutes, seconds = divmod(rem, 60)

    formated_time = ""

    if years and years > 10_000:
        return f"{years:.2e} Years"

    if years:
        formated_time += f"{years} Years "
    if months:
        formated_time += f"{months} Months "
    if days:
        formated_time += f"{days} Days "
    if hours:
        formated_time += f"{hours} Hours "
    if minutes:
        formated_time += f"{minutes} Minutes "
    if seconds:
        formated_time += f"{seconds} Seconds "

    if not formated_time:
        formated_time = "0 Seconds"

    return formated_time


def get_hash(pw: str) -> str:
    return sha1(pw.encode()).hexdigest().upper()


def temp_cache(func):
    tempdir = Path(tempfile.gettempdir())
    # tempfile_path = f"{tempdir}/passguard.cache"
    tempfile_path = tempdir / "passguard.cache"
    try:
        with open(tempfile_path, "r") as file:
            cache: dict[str, dict[str, int]] = json.load(file)
    except FileNotFoundError:
        cache: dict[str, dict[str, int]] = {}
    # TODO: handle other file errors

    def save_changes(cache: dict[str, dict[str, int]]):
        with open(tempfile_path, "w") as file:
            json.dump(cache, file)

    def inner(prefix: str):
        if prefix not in cache:
            cache[prefix] = func(prefix)
            save_changes(cache)

        return cache[prefix]

    return inner


@temp_cache
def get_suffuxes(prefix: str) -> dict[str, int]:

    try:
        base_url = "https://api.pwnedpasswords.com/range/"
        response = requests.get(f"{base_url}{prefix}", timeout=5)
    except:
        print(f"\n[!] Could not connect to pwnedpasswords for breach check")
        return {}

    if response.status_code != 200:
        return {}

    results: dict[str, int] = {}
    raw_result = response.text
    for line in raw_result.splitlines(False):
        if not line or line.count(":") != 1:
            continue
        suffix, num = line.split(":")
        results[suffix] = int(num)

    return results


def check_pwned(pw: str) -> None | int:

    hash = get_hash(pw)
    prefix, suffix = hash[:5], hash[5:]

    results = get_suffuxes(prefix)
    return results.get(suffix, None)


def generate_report(hash: str, scores: dict[str, int | bool], strength: StrengthScore):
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
    if scores["year_check"]:
        print("\033[91m[!] Password contains a year\033[0m")
    if scores["repeating_char"]:
        print("\033[91m[!] Password contains repeating characters\033[0m")
    if scores["consecutive_pattern"]:
        print("\033[91m[!] Password contains consecutive characters\033[0m")
    if scores["keyboard_pattern"]:
        print("\033[91m[!] Password contains a keyboard pattern\033[0m")
    if scores["been_pwned"]:
        print(
            f"\033[91m[!] Password has been breached {scores["been_pwned"] * -1} times\033[0m"
        )

    print("\n[!] Entropy")
    print(f"[#] Estimated Entropy: {scores['entropy_score']} bits")
    print(
        f"[#] Estimated time to guess: {format_time(pow(2, scores['entropy_score']-1) // 10_000_000_000)} at 10 billion guesses/sec"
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
    hash: str, scores: dict[str, int], strength: StrengthScore
) -> dict[str, StrengthScore | dict[str, int | bool]]:
    return {"strength": strength, "scores": scores}


def main(
    usr_password: str, json: bool = False
) -> None | dict[str, StrengthScore | dict[str, int | bool]]:

    scores: dict[str, int | bool] = {
        "length_score": check_length(usr_password),
        "uppercase_score": has_upper(usr_password),
        "lowercase_score": has_lower(usr_password),
        "digit_score": has_digits(usr_password),
        "special_char_score": has_special(usr_password),
        "repeating_char": repeating_pattern(usr_password) * -5,
        "consecutive_pattern": consecutive_pattern(usr_password) * -5,
        "common_password": check_list(usr_password, "./password.txt") * -5,
        "year_check": year_check(usr_password) * -5,
        "keyboard_pattern": keyboard_pattern(usr_password) * -5,
        "been_pwned": (check_pwned(usr_password) or 0) * -1,
        "entropy_score": 0,
    }

    total_score = sum(scores.values())

    strength: StrengthScore = (
        "Strong" if total_score == 6 else "Medium" if total_score > 2 else "Weak"
    )

    scores["entropy_score"] = entropy_entropy(len(usr_password), scores)

    if json:
        return generate_json(get_hash(usr_password), scores, strength)
    else:
        generate_report(get_hash(usr_password), scores, strength)


if __name__ == "__main__":
    usr_password: str = getpass("Enter password to verify: ")
    main(usr_password)
