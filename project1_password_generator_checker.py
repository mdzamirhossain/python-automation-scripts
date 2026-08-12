"""
Password strength checker and generator.

Checks a password against five criteria and reports every rule it fails,
then offers a generated alternative that is guaranteed to satisfy all of
them.

Uses the `secrets` module rather than `random`. `random` is a Mersenne
Twister: its output is predictable from previous values and the standard
library explicitly documents it as unsuitable for security purposes.
`secrets` draws from the operating system's cryptographic source.
"""

import getpass
import secrets
import string

MIN_LENGTH = 9
SPECIAL_CHARACTERS = string.punctuation

RULES = [
    (lambda p: len(p) >= MIN_LENGTH,
     f"Must be at least {MIN_LENGTH} characters long"),
    (lambda p: any(c.islower() for c in p),
     "Must contain a lowercase letter"),
    (lambda p: any(c.isupper() for c in p),
     "Must contain an uppercase letter"),
    (lambda p: any(c.isdigit() for c in p),
     "Must contain a digit"),
    (lambda p: any(c in SPECIAL_CHARACTERS for c in p),
     "Must contain a special character"),
]


def check_password(password):
    """Return a list of messages for every rule the password fails.

    An empty list means the password satisfies all criteria.
    """
    return [message for passes, message in RULES if not passes(password)]


def generate_password(length=16):
    """Generate a cryptographically secure password meeting all criteria.

    One character from each required category is placed first, the rest is
    filled at random, then the whole thing is shuffled so the guaranteed
    characters are not always in the same positions.
    """
    if length < MIN_LENGTH:
        raise ValueError(f"Length must be at least {MIN_LENGTH}")

    alphabet = string.ascii_letters + string.digits + SPECIAL_CHARACTERS

    required = [
        secrets.choice(string.ascii_lowercase),
        secrets.choice(string.ascii_uppercase),
        secrets.choice(string.digits),
        secrets.choice(SPECIAL_CHARACTERS),
    ]
    remaining = [secrets.choice(alphabet) for _ in range(length - len(required))]

    characters = required + remaining

    # secrets has no shuffle, so draw without replacement instead.
    shuffled = []
    while characters:
        index = secrets.randbelow(len(characters))
        shuffled.append(characters.pop(index))

    return "".join(shuffled)


def describe_strength(password):
    """Return a one-word rating based on how many rules the password passes."""
    passed = len(RULES) - len(check_password(password))
    return ["Very weak", "Weak", "Weak", "Medium", "Strong", "Very strong"][passed]


def main():
    password = getpass.getpass("Enter a password to check: ")

    if not password:
        print("No password entered.")
    else:
        failures = check_password(password)
        print(f"\nRating: {describe_strength(password)}")

        if failures:
            print("This password does not meet the following criteria:")
            for failure in failures:
                print(f"  - {failure}")
        else:
            print("This password meets all criteria.")

    print("\nSuggested password:")
    print(f"  {generate_password()}")


if __name__ == "__main__":
    main()
