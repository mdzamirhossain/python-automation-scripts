"""
Offline credential store — local command-line utility.

NOTE ON SECURITY:
This script uses base64 encoding, which is NOT encryption. It obscures
credentials from casual viewing of the file, but anyone can decode it
trivially. This is a learning exercise in file handling and CLI design,
not a secure password manager. For real use, see the `cryptography`
library (Fernet) or a dedicated tool such as KeePassXC or Bitwarden.
"""

import base64
import os

VAULT_FILE = "vault.txt"
SEPARATOR = "||"


def encode(text):
    """Obscure text using base64. Not encryption — see module docstring."""
    return base64.b64encode(text.encode()).decode()


def decode(text):
    """Reverse the base64 encoding."""
    return base64.b64decode(text.encode()).decode()


def password_strength(password):
    """Rate a password from Weak to Very Strong based on four criteria."""
    length = len(password)
    has_upper = any(c.isupper() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any(c in "!@#$%^&*().,<>" for c in password)

    score = sum([length >= 8, has_upper, has_digit, has_special])
    return ["Weak", "Medium", "Strong", "Very Strong"][min(score, 3)]


def read_all_entries():
    """Return every stored credential as a list of (website, username, password)."""
    if not os.path.exists(VAULT_FILE):
        return []

    entries = []
    with open(VAULT_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                decoded = decode(line)
                website, username, password = decoded.split(SEPARATOR, 2)
                entries.append((website, username, password))
            except (ValueError, base64.binascii.Error):
                print("Skipping a malformed entry.")
    return entries


def write_all_entries(entries):
    """Overwrite the vault file with the given list of entries."""
    with open(VAULT_FILE, "w", encoding="utf-8") as f:
        for website, username, password in entries:
            f.write(encode(SEPARATOR.join([website, username, password])) + "\n")


def add_credential():
    """Prompt for a new credential and append it to the vault."""
    website = input("Website: ").strip()
    username = input("Username: ").strip()
    password = input("Password: ").strip()

    if not (website and username and password):
        print("All three fields are required. Nothing saved.")
        return

    if SEPARATOR in website or SEPARATOR in username or SEPARATOR in password:
        print(f"Entries cannot contain '{SEPARATOR}'. Nothing saved.")
        return

    print(f"Password strength: {password_strength(password)}")

    with open(VAULT_FILE, "a", encoding="utf-8") as f:
        f.write(encode(SEPARATOR.join([website, username, password])) + "\n")

    print("Credential saved.")


def view_credentials(reveal=False):
    """List stored credentials. Passwords are masked unless reveal=True."""
    entries = read_all_entries()

    if not entries:
        print("No credentials stored yet.")
        return

    for index, (website, username, password) in enumerate(entries, start=1):
        shown = password if reveal else "*" * len(password)
        print(f"{index}. {website} | {username} | {shown}")


def update_password():
    """Replace the password on an existing entry."""
    entries = read_all_entries()

    if not entries:
        print("No credentials stored yet.")
        return

    view_credentials()

    try:
        choice = int(input("Which entry number do you want to update? "))
        if not 1 <= choice <= len(entries):
            print("That number is not in the list.")
            return
    except ValueError:
        print("Please enter a number.")
        return

    new_password = input("New password: ").strip()
    if not new_password:
        print("Password cannot be empty. Nothing changed.")
        return

    if SEPARATOR in new_password:
        print(f"Password cannot contain '{SEPARATOR}'. Nothing changed.")
        return

    website, username, _ = entries[choice - 1]
    entries[choice - 1] = (website, username, new_password)
    write_all_entries(entries)

    print(f"Password updated. Strength: {password_strength(new_password)}")


def main():
    while True:
        print("\nCredential Manager")
        print("1. Add credential")
        print("2. View credentials (masked)")
        print("3. Update password")
        print("4. Reveal a stored password")
        print("5. Exit")

        choice = input("Enter your choice: ").strip()

        match choice:
            case "1":
                add_credential()
            case "2":
                view_credentials()
            case "3":
                update_password()
            case "4":
                view_credentials(reveal=True)
            case "5":
                break
            case _:
                print("Invalid choice.")


if __name__ == "__main__":
    main()
