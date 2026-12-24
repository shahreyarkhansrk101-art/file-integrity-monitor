import hashlib
import json
from pathlib import Path
import argparse


BASE_DIR = Path(__file__).resolve().parent
TEST_FOLDER = BASE_DIR / "test_folder"
BASELINE_FILE = BASE_DIR / "baseline.json"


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


def build_snapshot(folder):
    """Build a dictionary containing relative file paths and hashes."""

    snapshot = {}

    for file_path in folder.rglob("*"):

        if file_path.is_file():
            relative_path = file_path.relative_to(folder).as_posix()
            file_hash = hash_file(file_path)

            if file_hash:
                snapshot[relative_path] = file_hash

    return snapshot


def save_baseline(snapshot):
    """Save the file snapshot into baseline.json."""

    with open(BASELINE_FILE, "w", encoding="utf-8") as file:
        json.dump(snapshot, file, indent=4)

    print(f"Baseline saved successfully: {BASELINE_FILE}")
    print(f"Total files recorded: {len(snapshot)}")


def load_baseline():
    """Load the previously saved baseline."""

    try:
        with open(BASELINE_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    except FileNotFoundError:
        print("Error: Baseline not found. Run baseline first.")
    except (json.JSONDecodeError, OSError) as error:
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


def main():
    parser = argparse.ArgumentParser(
        description="File Integrity Monitor"
    )

    parser.add_argument(
        "command",
        nargs="?",
        choices=["baseline", "check"],
        help="Create baseline or check file changes"
    )

    args = parser.parse_args()

    if not TEST_FOLDER.is_dir():
        print("Error: test_folder does not exist.")
        return

    if args.command == "baseline":
        print("\n===== CREATING BASELINE =====\n")
        snapshot = build_snapshot(TEST_FOLDER)
        save_baseline(snapshot)

    elif args.command == "check":
        check_changes()

    else:
        print("\n===== FILE INTEGRITY MONITOR =====\n")
        snapshot = build_snapshot(TEST_FOLDER)

        for file_path, file_hash in snapshot.items():
            print(f"File: {file_path}")
            print(f"SHA-256: {file_hash}")
            print("-" * 70)


if __name__ == "__main__":
    main()
