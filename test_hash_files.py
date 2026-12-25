import hashlib

from hash_files import hash_file, build_snapshot, compare_snapshots, scan_snapshot


def test_hash_file(tmp_path):
    file = tmp_path / "test.txt"
    file.write_text("Hello World")

    expected = hashlib.sha256(b"Hello World").hexdigest()

    assert hash_file(file) == expected


def test_build_snapshot(tmp_path):
    (tmp_path / "file1.txt").write_text("First file")

    subfolder = tmp_path / "subfolder"
    subfolder.mkdir()
    (subfolder / "file2.txt").write_text("Second file")

    snapshot = build_snapshot(tmp_path)

    assert "file1.txt" in snapshot
    assert "subfolder/file2.txt" in snapshot
    assert len(snapshot) == 2


def test_added_file():
    baseline = {"file1.txt": "hash1"}
    current = {
        "file1.txt": "hash1",
        "file2.txt": "hash2"
    }

    added, modified, deleted = compare_snapshots(baseline, current)

    assert added == {"file2.txt"}
    assert modified == set()
    assert deleted == set()


def test_modified_file():
    baseline = {"file1.txt": "old_hash"}
    current = {"file1.txt": "new_hash"}

    added, modified, deleted = compare_snapshots(baseline, current)

    assert modified == {"file1.txt"}
    assert added == set()
    assert deleted == set()


def test_deleted_file():
    baseline = {"file1.txt": "hash1"}
    current = {}

    added, modified, deleted = compare_snapshots(baseline, current)

    assert deleted == {"file1.txt"}
    assert added == set()
    assert modified == set()


def test_no_changes():
    baseline = {
        "file1.txt": "hash1",
        "file2.txt": "hash2"
    }

    current = baseline.copy()

    added, modified, deleted = compare_snapshots(baseline, current)

    assert added == set()
    assert modified == set()
    assert deleted == set()



def test_scan_snapshot_ignores_configured_patterns(tmp_path):
    (tmp_path / "keep.txt").write_text("Keep this file")
    (tmp_path / "ignored.tmp").write_text("Ignore this file")

    git_folder = tmp_path / ".git"
    git_folder.mkdir()
    (git_folder / "config").write_text("Ignore this directory")

    snapshot, errors = scan_snapshot(
        tmp_path,
        ignore_patterns=["*.tmp", ".git"]
    )

    assert "keep.txt" in snapshot
    assert "ignored.tmp" not in snapshot
    assert not any(path.startswith(".git/") for path in snapshot)
    assert errors == []
