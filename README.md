# File Integrity Monitor Using Python

## Project Overview

A Python-based File Integrity Monitor (FIM) that uses SHA-256 cryptographic hashing to detect unauthorized or unexpected file changes.

The application creates a baseline of existing files and compares future directory scans to identify added, modified, and deleted files. It also supports continuous monitoring, timestamped logging, configurable ignore patterns, and error handling.

## Features

- SHA-256 file hashing.
- Recursive directory scanning.
- Baseline creation and storage using JSON.
- Added, modified, and deleted file detection.
- Continuous monitoring at configurable intervals.
- Timestamped event logging using Python logging.
- Configurable ignore patterns.
- Coloured terminal alerts.
- Permission-error and disappearing-file handling.
- Clean shutdown using Ctrl+C.
- Automated testing using pytest.

## Technologies Used

- Python 3
- hashlib
- pathlib
- json
- argparse
- logging
- fnmatch
- pytest

## Project Structure

```text
file_integrity_monitor/
├── test_folder/
├── hash_files.py
├── test_hash_files.py
├── baseline.json
├── config.json
├── README.md
└── .gitignore
```
