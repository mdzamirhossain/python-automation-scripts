"""
File organiser — sorts files in a folder into subfolders by type.

Run with no arguments to organise the current directory, or pass a path:

    python3 project5_file_organiser.py ~/Downloads
    python3 project5_file_organiser.py ~/Downloads --dry-run

--dry-run shows what would move without touching anything, which is worth
using the first time you point this at a folder you care about.
"""

import argparse
import os
import shutil

EXTENSION_MAP = {
    "Documents": [".pdf", ".doc", ".docx", ".odt", ".rtf"],
    "Spreadsheets": [".xlsx", ".xls", ".csv", ".ods"],
    "Presentations": [".pptx", ".ppt", ".odp"],
    "Images": [".png", ".jpg", ".jpeg", ".gif", ".webp", ".heic", ".svg"],
    "Videos": [".mp4", ".mov", ".avi", ".mkv"],
    "Audio": [".mp3", ".wav", ".m4a", ".flac"],
    "Archives": [".zip", ".tar", ".gz", ".rar", ".7z"],
    "Code": [".py", ".js", ".html", ".css", ".json", ".sql", ".sh"],
    "TextFiles": [".txt", ".md"],
}

DEFAULT_FOLDER = "Others"

# Extensions browsers use for in-progress downloads. Moving these corrupts
# the download, so they are always skipped.
PARTIAL_EXTENSIONS = {".crdownload", ".download", ".part", ".tmp"}


def get_destination_folder(filename):
    """Return the subfolder name a given file belongs in."""
    extension = os.path.splitext(filename)[1].lower()
    for folder, extensions in EXTENSION_MAP.items():
        if extension in extensions:
            return folder
    return DEFAULT_FOLDER


def resolve_collision(destination_path):
    """Return a path that does not already exist, appending _1, _2 and so on.

    Prevents shutil.move from silently overwriting an existing file.
    """
    if not os.path.exists(destination_path):
        return destination_path

    base, extension = os.path.splitext(destination_path)
    counter = 1
    while os.path.exists(f"{base}_{counter}{extension}"):
        counter += 1
    return f"{base}_{counter}{extension}"


def should_skip(filename, folder_path, script_name):
    """Return a reason string if the file should be left alone, else None."""
    if filename.startswith("."):
        return "hidden file"
    if filename == script_name:
        return "this script"
    if os.path.splitext(filename)[1].lower() in PARTIAL_EXTENSIONS:
        return "incomplete download"
    if not os.path.isfile(os.path.join(folder_path, filename)):
        return "not a file"
    return None


def sort_files(folder_path, dry_run=False):
    """Move every eligible file into a subfolder by type.

    Returns a dict of counts: moved, skipped, failed.
    """
    script_name = os.path.basename(__file__)
    counts = {"moved": 0, "skipped": 0, "failed": 0}
    existing_folders = set(EXTENSION_MAP) | {DEFAULT_FOLDER}

    for filename in sorted(os.listdir(folder_path)):
        if filename in existing_folders:
            continue

        reason = should_skip(filename, folder_path, script_name)
        if reason:
            counts["skipped"] += 1
            continue

        source = os.path.join(folder_path, filename)
        folder_name = get_destination_folder(filename)
        destination_folder = os.path.join(folder_path, folder_name)
        destination = resolve_collision(
            os.path.join(destination_folder, filename))

        if dry_run:
            print(f"  would move  {filename}  ->  {folder_name}/")
            counts["moved"] += 1
            continue

        try:
            os.makedirs(destination_folder, exist_ok=True)
            shutil.move(source, destination)
            renamed = os.path.basename(destination) != filename
            note = f"  (renamed to {os.path.basename(destination)})" if renamed else ""
            print(f"  moved  {filename}  ->  {folder_name}/{note}")
            counts["moved"] += 1
        except OSError as error:
            print(f"  failed  {filename}: {error}")
            counts["failed"] += 1

    return counts


def main():
    parser = argparse.ArgumentParser(
        description="Sort files in a folder into subfolders by file type.")
    parser.add_argument(
        "folder", nargs="?", default=os.getcwd(),
        help="folder to organise (default: current directory)")
    parser.add_argument(
        "--dry-run", action="store_true",
        help="show what would move without moving anything")
    arguments = parser.parse_args()

    folder = os.path.abspath(os.path.expanduser(arguments.folder))

    if not os.path.isdir(folder):
        print(f"Not a directory: {folder}")
        return

    print(f"{'Previewing' if arguments.dry_run else 'Organising'}: {folder}\n")
    counts = sort_files(folder, dry_run=arguments.dry_run)

    verb = "would be moved" if arguments.dry_run else "moved"
    print(f"\n{counts['moved']} file(s) {verb}, "
          f"{counts['skipped']} skipped, {counts['failed']} failed.")


if __name__ == "__main__":
    main()
