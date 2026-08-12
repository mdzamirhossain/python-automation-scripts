"""
Daily learning journal — appends timestamped entries to a plain text file.

    python3 project7_daily_learning_journal_logger.py
    python3 project7_daily_learning_journal_logger.py --view
    python3 project7_daily_learning_journal_logger.py --view 5

Entries are appended, never overwritten, so the file builds into a running
log. Plain text keeps it readable and greppable without this script.
"""

import argparse
import datetime
import os

JOURNAL_FILE = "learning_journal.txt"
SEPARATOR = "-" * 60
DATE_FORMAT = "%Y-%m-%d  %H:%M"


def add_entry(journal_file=JOURNAL_FILE):
    """Prompt for an entry and append it to the journal."""
    entry = input("What did you learn today? ").strip()

    if not entry:
        print("Nothing entered. Journal unchanged.")
        return False

    rating = input("Rate your productivity 1-5 (optional): ").strip()

    if rating:
        if not rating.isdigit() or not 1 <= int(rating) <= 5:
            print("Rating must be a number from 1 to 5. Saving without it.")
            rating = ""

    timestamp = datetime.datetime.now().strftime(DATE_FORMAT)

    lines = [f"\n{timestamp}", entry]
    if rating:
        lines.append(f"Productivity: {rating}/5")
    lines.append(SEPARATOR)

    try:
        with open(journal_file, "a", encoding="utf-8") as handle:
            handle.write("\n".join(lines) + "\n")
    except OSError as error:
        print(f"Could not write to {journal_file}: {error}")
        return False

    print(f"\nSaved to {journal_file}")
    return True


def view_entries(count=None, journal_file=JOURNAL_FILE):
    """Print the journal, or only the most recent `count` entries."""
    if not os.path.exists(journal_file):
        print(f"No journal yet. Run without --view to create {journal_file}.")
        return

    with open(journal_file, "r", encoding="utf-8") as handle:
        content = handle.read().strip()

    if not content:
        print("The journal is empty.")
        return

    if count is None:
        print(content)
        return

    entries = [block.strip() for block in content.split(SEPARATOR) if block.strip()]
    recent = entries[-count:]

    print(f"Showing the {len(recent)} most recent of {len(entries)} entries.\n")
    for entry in recent:
        print(entry)
        print(SEPARATOR)


def main():
    parser = argparse.ArgumentParser(
        description="Log what you learned today to a running text journal.")
    parser.add_argument(
        "--view", nargs="?", type=int, const=0, default=None,
        metavar="N",
        help="show the journal; optionally limit to the N most recent entries")
    arguments = parser.parse_args()

    if arguments.view is not None:
        view_entries(count=arguments.view or None)
    else:
        add_entry()


if __name__ == "__main__":
    main()
