import argparse
import fnmatch
import hashlib
import json
import logging
import os
import sys
import time
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
CONFIG_FILE = BASE_DIR / "config.json"
BASELINE_FILE = BASE_DIR / "baseline.json"
LOG_FILE = BASE_DIR / "filewatch.log"


def load_config():
    """Load monitoring configuration."""

    defaults = {
        "monitoring": {
            "folder": "test_folder",
            "interval": 5
        },
        "ignore_patterns": [
            "*.tmp",
            "*.temp",
            "*.log",
            ".git",
            ".venv",
            "__pycache__",
            ".pytest_cache"
        ]
    }

    try:
        with CONFIG_FILE.open("r", encoding="utf-8") as file:
            config = json.load(file)

        if not isinstance(config, dict):
            raise ValueError("Configuration must be a JSON object.")

        monitoring = config.get("monitoring", {})

        if not isinstance(monitoring, dict):
            raise ValueError("'monitoring' must be an object.")

        interval = monitoring.get("interval", 5)

        if (
            isinstance(interval, bool)
            or not isinstance(interval, (int, float))
            or interval <= 0
        ):
            raise ValueError("Monitoring interval must be positive.")

        patterns = config.get("ignore_patterns", [])

        if not isinstance(patterns, list) or not all(
            isinstance(pattern, str) for pattern in patterns
        ):
            raise ValueError("'ignore_patterns' must be a list of strings.")

        defaults["monitoring"].update(monitoring)
        defaults["ignore_patterns"] = patterns

        return defaults

    except FileNotFoundError:
        print("Warning: config.json not found. Using defaults.")
    except (json.JSONDecodeError, OSError, ValueError) as error:
        print(f"Configuration error: {error}. Using defaults.")

    return defaults


CONFIG = load_config()
TEST_FOLDER = BASE_DIR / CONFIG["monitoring"]["folder"]


def setup_logging():
    """Configure timestamped file logging."""

    logger = logging.getLogger("file_integrity_monitor")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    if not logger.handlers:
        handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
        handler.setFormatter(
            logging.Formatter(
                "%(asctime)s | %(levelname)s | %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S"
            )
        )
        logger.addHandler(handler)

    return logger


def is_ignored(relative_path, patterns):
    """Check whether a file or directory matches an ignore pattern."""

    relative_path = Path(relative_path).as_posix()
    parts = Path(relative_path).parts

    for pattern in patterns:
        if (
            fnmatch.fnmatch(relative_path, pattern)
            or fnmatch.fnmatch(Path(relative_path).name, pattern)
            or any(fnmatch.fnmatch(part, pattern) for part in parts)
        ):
            return True

    return False


def hash_file(path):
    """Calculate SHA-256 hash of a file."""

    sha256 = hashlib.sha256()

    try:
        with open(path, "rb") as file:
            while True:
                chunk = file.read(4096)

                if not chunk:
                    break

                sha256.update(chunk)

        return sha256.hexdigest()

    except (FileNotFoundError, PermissionError, OSError) as error:
        print(f"Error reading {path}: {error}")
        return None


def scan_snapshot(folder, ignore_patterns=None):
    """
    Build a snapshot and collect scanning errors.

    An incomplete scan must not be treated as evidence of file deletion.
    """

    snapshot = {}
    errors = []

    if ignore_patterns is None:
        ignore_patterns = CONFIG["ignore_patterns"]

    folder = Path(folder)

    def handle_walk_error(error):
        errors.append(str(error))

    try:
        for root, directories, filenames in os.walk(
            folder,
            topdown=True,
            onerror=handle_walk_error,
            followlinks=False
        ):
            root_path = Path(root)

            directories[:] = [
                name for name in directories
                if not is_ignored(
                    (root_path / name).relative_to(folder),
                    ignore_patterns
                )
            ]

            for filename in filenames:
                file_path = root_path / filename
                relative_path = file_path.relative_to(folder).as_posix()

                if is_ignored(relative_path, ignore_patterns):
                    continue

                try:
                    if not file_path.is_file():
                        continue

                    file_hash = hash_file(file_path)

                    if file_hash is None:
                        errors.append(f"Unable to hash: {file_path}")
                    else:
                        snapshot[relative_path] = file_hash

                except (FileNotFoundError, PermissionError, OSError) as error:
                    errors.append(f"{file_path}: {error}")

    except (FileNotFoundError, PermissionError, OSError) as error:
        errors.append(f"Cannot scan {folder}: {error}")

    return snapshot, errors


def build_snapshot(folder, ignore_patterns=None):
    """Build a file snapshot while respecting ignore patterns."""

    snapshot, _ = scan_snapshot(folder, ignore_patterns)
    return snapshot


def save_baseline(snapshot):
    """Save the file snapshot into baseline.json."""

    with BASELINE_FILE.open("w", encoding="utf-8") as file:
        json.dump(snapshot, file, indent=4)

    print(f"Baseline saved successfully: {BASELINE_FILE}")
    print(f"Total files recorded: {len(snapshot)}")


def load_baseline():
    """Load the previously saved baseline."""

    try:
        with BASELINE_FILE.open("r", encoding="utf-8") as file:
            baseline = json.load(file)

        if not isinstance(baseline, dict):
            raise ValueError("Baseline must contain a JSON object.")

        return baseline

    except FileNotFoundError:
        print("Error: Baseline not found. Run baseline first.")
    except (json.JSONDecodeError, OSError, ValueError) as error:
        print(f"Error loading baseline: {error}")

    return None


def compare_snapshots(baseline, current):
    """Identify added, modified and deleted files."""

    baseline_files = set(baseline.keys())
    current_files = set(current.keys())

    added = current_files - baseline_files
    deleted = baseline_files - current_files

    modified = {
        path for path in baseline_files & current_files
        if baseline[path] != current[path]
    }

    return added, modified, deleted


def display_changes(added, modified, deleted, logger):
    """Log changes and display coloured terminal alerts."""

    colors = {
        "added": "\033[92m",
        "modified": "\033[93m",
        "deleted": "\033[91m",
        "reset": "\033[0m"
    }

    changes = [
        ("ADDED", added, "added"),
        ("MODIFIED", modified, "modified"),
        ("DELETED", deleted, "deleted")
    ]

    detected = False

    for label, files, color_key in changes:
        for filename in sorted(files):
            detected = True

            logger.warning("%s: %s", label, filename)

            print(
                f"{colors[color_key]}[ALERT: {label}] "
                f"{filename}{colors['reset']}",
                flush=True
            )

    if not detected:
        print("No changes detected. Files remain intact.", flush=True)

    return detected


def check_changes():
    """Compare current files against the saved baseline."""

    baseline = load_baseline()

    if baseline is None:
        return

    current = build_snapshot(TEST_FOLDER)

    added, modified, deleted = compare_snapshots(baseline, current)

    print("\n===== FILE INTEGRITY REPORT =====")

    print("\n[ADDED FILES]")
    for path in sorted(added):
        print(f"+ {path}")

    print("\n[MODIFIED FILES]")
    for path in sorted(modified):
        print(f"* {path}")

    print("\n[DELETED FILES]")
    for path in sorted(deleted):
        print(f"- {path}")

    if not added and not modified and not deleted:
        print("\nNo changes detected. All files are intact.")

    print("\n===== SCAN COMPLETE =====")


def watch_folder(interval):
    """Continuously monitor files for integrity changes."""

    baseline = load_baseline()

    if baseline is None:
        return

    logger = setup_logging()

    print("\n========== CONTINUOUS FILE MONITOR ==========")
    print(f"Monitoring folder: {TEST_FOLDER}")
    print(f"Scan interval: {interval} seconds")
    print(f"Log file: {LOG_FILE}")
    print("Press Ctrl+C to stop monitoring.\n")

    logger.info("Monitoring started: %s", TEST_FOLDER)

    previous_snapshot = None

    try:
        while True:
            current_snapshot, errors = scan_snapshot(TEST_FOLDER)

            if errors:
                for error in errors:
                    logger.error("Scan error: %s", error)
                    print(f"\033[91m[SCAN ERROR] {error}\033[0m")

                print(
                    "Incomplete scan. Skipping comparison to avoid "
                    "false deletion alerts."
                )

            else:
                if previous_snapshot is None:
                    print("Initial comparison against saved baseline:")

                    added, modified, deleted = compare_snapshots(
                        baseline,
                        current_snapshot
                    )

                else:
                    added, modified, deleted = compare_snapshots(
                        previous_snapshot,
                        current_snapshot
                    )

                display_changes(added, modified, deleted, logger)

                previous_snapshot = current_snapshot

            time.sleep(interval)

    except KeyboardInterrupt:
        print("\n\nMonitoring stopped safely. Goodbye!")
        logger.info("Monitoring stopped by user.")

    finally:
        for handler in logger.handlers[:]:
            handler.close()
            logger.removeHandler(handler)


def main():
    parser = argparse.ArgumentParser(
        description="Python File Integrity Monitor"
    )

    parser.add_argument(
        "command",
        nargs="?",
        choices=["baseline", "check", "watch"],
        help="Create baseline, check changes, or monitor continuously"
    )

    parser.add_argument(
        "--interval",
        type=float,
        help="Override monitoring interval in seconds"
    )

    args = parser.parse_args()

    if args.interval is not None and args.interval <= 0:
        parser.error("--interval must be greater than zero.")

    if not TEST_FOLDER.is_dir():
        print(f"Error: Monitoring folder does not exist: {TEST_FOLDER}")
        return

    if args.command == "baseline":
        print("\n===== CREATING BASELINE =====\n")
        snapshot = build_snapshot(TEST_FOLDER)
        save_baseline(snapshot)

    elif args.command == "check":
        check_changes()

    elif args.command == "watch":
        interval = (
            args.interval
            if args.interval is not None
            else CONFIG["monitoring"]["interval"]
        )
        watch_folder(interval)

    else:
        print("\n===== FILE INTEGRITY MONITOR =====\n")

        snapshot = build_snapshot(TEST_FOLDER)

        for file_path, file_hash in snapshot.items():
            print(f"File: {file_path}")
            print(f"SHA-256: {file_hash}")
            print("-" * 70)


if __name__ == "__main__":
    main()
