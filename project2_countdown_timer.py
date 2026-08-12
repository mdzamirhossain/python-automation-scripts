"""
Countdown timer — counts down from a given number of seconds.

    python3 project2_countdown_timer.py
    python3 project2_countdown_timer.py 90

Displays the remaining time in-place using a carriage return, so the
terminal shows a single updating line rather than one line per second.
"""

import argparse
import sys
import time


def prompt_for_seconds():
    """Ask for a duration until a valid positive whole number is given."""
    while True:
        raw = input("Enter the time in seconds: ").strip()
        try:
            seconds = int(raw)
        except ValueError:
            print("Please enter a whole number.")
            continue

        if seconds < 1:
            print("Please enter a number greater than 0.")
            continue

        return seconds


def format_duration(total_seconds):
    """Format seconds as HH:MM:SS, dropping the hours when they are zero."""
    hours, remainder = divmod(total_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)

    if hours:
        return f"{hours:02}:{minutes:02}:{seconds:02}"
    return f"{minutes:02}:{seconds:02}"


def countdown(total_seconds):
    """Count down to zero, updating a single terminal line each second."""
    print("\nTimer started. Press Ctrl+C to cancel.\n")

    try:
        for remaining in range(total_seconds, 0, -1):
            print(f"  Time left: {format_duration(remaining)}  ",
                  end="\r", flush=True)
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\nTimer cancelled.")
        return False

    print(f"  Time left: {format_duration(0)}  ")
    print("\nTime's up.")
    return True


def main():
    parser = argparse.ArgumentParser(description="A command-line countdown timer.")
    parser.add_argument(
        "seconds", nargs="?", type=int,
        help="duration in seconds (prompted for if omitted)")
    arguments = parser.parse_args()

    if arguments.seconds is None:
        total_seconds = prompt_for_seconds()
    elif arguments.seconds < 1:
        print("Duration must be greater than 0.")
        sys.exit(1)
    else:
        total_seconds = arguments.seconds

    countdown(total_seconds)


if __name__ == "__main__":
    main()
