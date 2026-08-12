"""
Folder watcher — automatically files new downloads by type as they arrive.

Watches a folder and moves each newly created file into a subfolder based
on its extension. Runs until interrupted with Ctrl+C.

    python3 project8_watchdog_to_monitor_events.py
    python3 project8_watchdog_to_monitor_events.py ~/Desktop

Requires: pip install watchdog

Three problems this handles that a naive version does not:

1. Browsers create a placeholder the instant a download begins
   (.crdownload in Chrome, .download in Safari). Acting on that event
   moves a partial file and corrupts it, so those extensions are ignored
   and the finished file is caught by the rename event instead.
2. Even a normal file may still be being written when the event fires, so
   the size is polled until it stops changing before the move happens.
3. Moving onto an existing filename silently destroys the old file, so
   collisions are renamed rather than overwritten.
"""

import argparse
import logging
import os
import shutil
import sys
import time

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

EXTENSION_MAP = {
    "Documents": [".pdf", ".doc", ".docx", ".odt", ".rtf"],
    "Spreadsheets": [".xlsx", ".xls", ".csv", ".ods"],
    "Presentations": [".pptx", ".ppt", ".odp"],
    "Images": [".png", ".jpg", ".jpeg", ".gif", ".webp", ".heic", ".svg"],
    "Videos": [".mp4", ".mov", ".avi", ".mkv"],
    "Audio": [".mp3", ".wav", ".m4a", ".flac"],
    "Archives": [".zip", ".tar", ".gz", ".rar", ".7z"],
}

DEFAULT_FOLDER = "Others"
PARTIAL_EXTENSIONS = {".crdownload", ".download", ".part", ".tmp", ".partial"}

STABILITY_POLL_SECONDS = 0.5
STABILITY_TIMEOUT_SECONDS = 60

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


def get_destination_folder(filename):
    """Return the subfolder name a given file belongs in."""
    extension = os.path.splitext(filename)[1].lower()
    for folder, extensions in EXTENSION_MAP.items():
        if extension in extensions:
            return folder
    return DEFAULT_FOLDER


def resolve_collision(destination_path):
    """Return a path that does not already exist, appending _1, _2 and so on."""
    if not os.path.exists(destination_path):
        return destination_path

    base, extension = os.path.splitext(destination_path)
    counter = 1
    while os.path.exists(f"{base}_{counter}{extension}"):
        counter += 1
    return f"{base}_{counter}{extension}"


def wait_until_stable(filepath, timeout=STABILITY_TIMEOUT_SECONDS):
    """Block until the file size stops changing, or the timeout expires.

    Returns True if the file settled, False if it vanished or timed out.
    """
    deadline = time.time() + timeout
    last_size = -1

    while time.time() < deadline:
        try:
            current_size = os.path.getsize(filepath)
        except OSError:
            return False

        if current_size == last_size and current_size > 0:
            return True

        last_size = current_size
        time.sleep(STABILITY_POLL_SECONDS)

    return False


class FileMoverHandler(FileSystemEventHandler):
    """Moves files into type-based subfolders as they appear."""

    def __init__(self, watch_folder):
        super().__init__()
        self.watch_folder = watch_folder
        self.managed_folders = set(EXTENSION_MAP) | {DEFAULT_FOLDER}

    def on_created(self, event):
        if not event.is_directory:
            self.handle(event.src_path)

    def on_moved(self, event):
        # Browsers rename the partial file to its final name when the
        # download completes, which arrives as a move event, not a create.
        if not event.is_directory:
            self.handle(event.dest_path)

    def handle(self, filepath):
        filename = os.path.basename(filepath)
        extension = os.path.splitext(filename)[1].lower()

        if filename.startswith("."):
            return

        if extension in PARTIAL_EXTENSIONS:
            logger.info("waiting   %s (download in progress)", filename)
            return

        # Ignore anything already inside one of our own subfolders.
        parent = os.path.basename(os.path.dirname(filepath))
        if parent in self.managed_folders:
            return

        if not wait_until_stable(filepath):
            logger.warning("skipped   %s (never finished writing)", filename)
            return

        folder_name = get_destination_folder(filename)
        destination_folder = os.path.join(self.watch_folder, folder_name)
        destination = resolve_collision(
            os.path.join(destination_folder, filename))

        try:
            os.makedirs(destination_folder, exist_ok=True)
            shutil.move(filepath, destination)
        except OSError as error:
            logger.error("failed    %s: %s", filename, error)
            return

        if os.path.basename(destination) != filename:
            logger.info("moved     %s -> %s/%s (renamed)",
                        filename, folder_name, os.path.basename(destination))
        else:
            logger.info("moved     %s -> %s/", filename, folder_name)


def main():
    parser = argparse.ArgumentParser(
        description="Watch a folder and file new arrivals by type.")
    parser.add_argument(
        "folder", nargs="?", default="~/Downloads",
        help="folder to watch (default: ~/Downloads)")
    arguments = parser.parse_args()

    watch_folder = os.path.abspath(os.path.expanduser(arguments.folder))

    if not os.path.isdir(watch_folder):
        logger.error("Not a directory: %s", watch_folder)
        sys.exit(1)

    handler = FileMoverHandler(watch_folder)
    observer = Observer()
    observer.schedule(handler, path=watch_folder, recursive=False)
    observer.start()

    logger.info("Watching %s — press Ctrl+C to stop", watch_folder)

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Stopping.")
        observer.stop()

    observer.join()


if __name__ == "__main__":
    main()
