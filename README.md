# File Integrity Monitor Using Python

## Project Overview

A Python-based File Integrity Monitor (FIM) that uses SHA-256 cryptographic hashing to detect changes in files.

The application creates a baseline of existing files and compares future directory scans against that baseline to identify added, modified, and deleted files.

## Features

- SHA-256 file hashing.
- Recursive directory scanning.
- Baseline creation and storage using JSON.
- Added file detection.
- Modified file detection.
- Deleted file detection.
- Automated testing using pytest.

## Technologies Used

- Python 3
- hashlib
- pathlib
- json
- argparse
- pytest

## Project Structure

```text
file_integrity_monitor/
├── test_folder/
├── hash_files.py
├── test_hash_files.py
├── baseline.json
├── README.md
└── .gitignore
```

## Installation

Create a virtual environment:

```bash
python3 -m venv .venv
```

Install pytest:

```bash
.venv/bin/pip install pytest
```

## Usage

Display file hashes:

```bash
python3 hash_files.py
```

Create a baseline:

```bash
python3 hash_files.py baseline
```

Check for changes:

```bash
python3 hash_files.py check
```

## Change Detection

The application compares the current file snapshot with the saved baseline.

- Added: Files that exist in the current snapshot but not in the baseline.
- Modified: Files whose SHA-256 hashes differ.
- Deleted: Files that existed in the baseline but are no longer present.

## Automated Testing

Run the test suite:

```bash
.venv/bin/python -m pytest -v
```

The project includes six automated tests covering hashing, recursive scanning, added files, modified files, deleted files, and unchanged files.

## Security and Ethical Considerations

This tool is intended for monitoring files in directories that I own or have explicit permission to monitor.

## Conclusion

This project demonstrates the fundamentals of file integrity monitoring through cryptographic hashing, baseline management, directory scanning, change detection, and automated testing.
