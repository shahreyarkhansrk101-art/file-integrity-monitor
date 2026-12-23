import hashlib
from pathlib import Path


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


def main():
    test_folder = Path("test_folder")

    if not test_folder.exists():
        print("Error: test_folder does not exist.")
        return

    print("\n===== FILE INTEGRITY MONITOR =====\n")

    for file_path in sorted(test_folder.iterdir()):

        if file_path.is_file():
            file_hash = hash_file(file_path)

            if file_hash:
                print(f"File: {file_path.name}")
                print(f"SHA-256: {file_hash}")
                print("-" * 70)


if __name__ == "__main__":
    main()

