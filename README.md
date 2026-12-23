# File Integrity Monitor Using Python

## Project Overview

This project demonstrates file integrity monitoring using Python and the SHA-256 cryptographic hashing algorithm.

The program scans files inside a designated test folder, calculates their SHA-256 hashes, and displays the results.

It demonstrates how even a small modification to a file produces a different hash value.

## Technologies Used

- Python 3
- hashlib
- pathlib
- SHA-256

## Project Structure

```text
file-integrity-monitor/
├── test_folder/
│   ├── file1.txt
│   ├── file2.txt
│   ├── file3.txt
│   ├── file4.txt
│   ├── file5.txt
│   └── file6.txt
├── hash_files.py
└── README.md
```

## How It Works

1. The program accesses the test_folder directory.
2. It identifies the files inside the directory.
3. It reads each file in binary mode.
4. It calculates the SHA-256 hash using Python's hashlib library.
5. It displays the filename and its corresponding hash.
6. It handles missing or unreadable files without terminating unexpectedly.

## How to Run

Make sure Python 3 is installed.

Run the following command:

```bash
python3 hash_files.py
```

## Testing File Integrity

To test the program:

1. Run the script and record the SHA-256 hash of a file.
2. Modify one character in that file.
3. Run the script again.
4. Compare the previous and new hash values.

The modified file should produce a different SHA-256 hash.

Running the program again without modifying the files should produce identical hashes.

## Legal and Ethical Considerations

Scanning or attacking systems that you do not own or have written permission to test is illegal.

This tool is designed exclusively to monitor files inside my own test folder. It must only be used on systems and files that I own or have explicit permission to monitor.

## Conclusion

This project demonstrates the use of cryptographic hashing for file integrity verification and introduces the foundation of File Integrity Monitoring (FIM).
