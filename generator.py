import os
import re
import secrets
import string

# Enable ANSI escape codes on Windows terminals when needed
os.system("")

RED = "\033[91m"
BOLD = "\033[1m"
RESET = "\033[0m"

NAME_BANNER = rf"""{RED}{BOLD}
#   #  #####  #   #  #  #    ###   #####   ###   #   #   ###   ####    ###   ####   #   #   ###   #   #
#   #  #      ##  #  # #    #   #    #    #   #  #   #  #   #  #   #  #   #  #   #  #   #  #   #  ##  #
#   #  ####   # # #  ##     #####    #    #####  #   #  #####  ####   #####  #   #  #####  #####  # # #
 # #   #      #  ##  # #    #   #    #    #   #   # #   #   #  #  #   #   #  #   #  #   #  #   #  #  ##
  #    #####  #   #  #  #   #   #    #    #   #    #    #   #  #   #  #   #  ####   #   #  #   #  #   #
{RESET}"""

TOOL_TITLE = f"{RED}{BOLD}=== PASSWORD GENERATOR & STRENGTH CHECKER ==={RESET}\n"

LEET_MAP = str.maketrans({
    "a": "@",
    "e": "3",
    "i": "!",
    "o": "0",
    "s": "$",
    "t": "7",
})


def clean_word(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9]", "", text.strip())


def stylize_fragment(word: str) -> str:
    cleaned = clean_word(word)
    if not cleaned:
        return ""
    cased = "".join(
        ch.upper() if idx % 2 == 0 else ch.lower()
        for idx, ch in enumerate(cleaned[:5])
    )
    return cased.translate(LEET_MAP)


def generate_normal_password(
    name: str,
    favorite_thing: str,
    nickname: str,
    lucky_number: str,
    length: int = 16,
) -> str:
    """Keeps your words readable and combines them with symbols and digits."""
    symbols = "!@#$%&*_-+"
    sep1 = secrets.choice(symbols)
    sep2 = secrets.choice(symbols)

    parts = [
        clean_word(name).capitalize(),
        clean_word(favorite_thing).capitalize(),
        clean_word(nickname).capitalize(),
    ]
    parts = [p for p in parts if p]

    num = clean_word(lucky_number) or str(secrets.randbelow(90) + 10)
    base = sep1.join(parts) + sep2 + num

    # Ensure uppercase, lowercase, digit, and symbol are all present
    if not re.search(r"[A-Z]", base):
        base = secrets.choice(string.ascii_uppercase) + base
    if not re.search(r"[a-z]", base):
        base += secrets.choice(string.ascii_lowercase)

    # Pad with random characters only if shorter than requested length
    all_chars = string.ascii_letters + string.digits + symbols
    while len(base) < length:
        base += secrets.choice(all_chars)

    return base


def generate_scrambled_password(
    name: str,
    favorite_thing: str,
    nickname: str,
    lucky_number: str,
    length: int = 16,
) -> str:
    """Applies character substitutions and shuffles with random salt."""
    length = max(12, length)
    symbols = "!@#$%^&*-_=+"
    all_chars = string.ascii_letters + string.digits + symbols

    fragments = [
        stylize_fragment(name),
        stylize_fragment(favorite_thing),
        stylize_fragment(nickname),
        clean_word(lucky_number)[:4],
    ]
    base = "".join(frag for frag in fragments if frag)

    required = [
        secrets.choice(string.ascii_uppercase),
        secrets.choice(string.ascii_lowercase),
        secrets.choice(string.digits),
        secrets.choice(symbols),
    ]

    salt_needed = max(4, length - len(base))
    salt = [secrets.choice(all_chars) for _ in range(salt_needed)]

    chars = list(base) + required + salt
    secrets.SystemRandom().shuffle(chars)
    return "".join(chars[: max(length, len(chars))])


def check_password_strength(password: str, user_hints: list[str]) -> dict:
    score = 0
    feedback = []

    has_upper = bool(re.search(r"[A-Z]", password))
    has_lower = bool(re.search(r"[a-z]", password))
    has_digit = bool(re.search(r"\d", password))
    has_symbol = bool(re.search(r"[^A-Za-z0-9]", password))

    if len(password) >= 16:
        score += 3
    elif len(password) >= 12:
        score += 2
    elif len(password) >= 8:
        score += 1
    else:
        feedback.append("Use at least 12 characters.")

    for condition, msg in [
        (has_upper, "Add uppercase letters (A-Z)."),
        (has_lower, "Add lowercase letters (a-z)."),
        (has_digit, "Add numbers (0-9)."),
        (has_symbol, "Add special symbols (!@#$...)."),
    ]:
        if condition:
            score += 1
        else:
            feedback.append(msg)

    lower_pw = password.lower()
    exposed_hints = [
        hint.strip().lower()
        for hint in user_hints
        if len(hint.strip()) >= 3 and hint.strip().lower() in lower_pw
    ]
    if exposed_hints:
        score = max(0, score - 2)
        feedback.append(
            f"Contains readable personal info ({', '.join(exposed_hints)}); easier to remember, but easier to guess if someone knows you."
        )

    if re.search(r"(.)\1{2,}", password):
        score = max(0, score - 1)
        feedback.append("Avoid repeating the same character 3+ times in a row.")

    if score >= 6:
        rating = "VERY STRONG"
    elif score >= 4:
        rating = "STRONG"
    elif score >= 2:
        rating = "MODERATE"
    else:
        rating = "WEAK"

    return {
        "score": score,
        "max_score": 7,
        "rating": rating,
        "feedback": feedback,
    }


def main() -> None:
    print(NAME_BANNER)
    print(TOOL_TITLE)
    print("[*] Enter details to generate and audit a password:\n")

    name = input("Enter your name: ")
    favorite_thing = input("Enter your favorite thing: ")
    nickname = input("Enter your nickname: ")
    lucky_number = input("Enter your lucky number: ")

    print("\nSelect password style:")
    print("  [1] Normal   (Readable words + symbols/numbers)")
    print("  [2] Scrambled (Mixed & substituted for maximum security)")
    mode = input("Choose [1 or 2, default 1]: ").strip()

    length_input = input("Minimum password length [default 16]: ").strip()
    desired_length = int(length_input) if length_input.isdigit() else 16

    if mode == "2":
        password = generate_scrambled_password(
            name=name,
            favorite_thing=favorite_thing,
            nickname=nickname,
            lucky_number=lucky_number,
            length=desired_length,
        )
    else:
        password = generate_normal_password(
            name=name,
            favorite_thing=favorite_thing,
            nickname=nickname,
            lucky_number=lucky_number,
            length=desired_length,
        )

    result = check_password_strength(
        password, [name, favorite_thing, nickname, lucky_number]
    )

    print("\n[+] Generated Password :", password)
    print(f"[+] Strength Rating    : {result['rating']} ({result['score']}/{result['max_score']})")
    if result["feedback"]:
        print("[!] Note:")
        for item in result["feedback"]:
            print(f"    - {item}")


if __name__ == "__main__":
    main()
