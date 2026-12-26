import hashlib
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("sync_site", ROOT / "tools/sync_site.py")
sync_site = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync_site)


@pytest.fixture
def workspace(tmp_path):
    (tmp_path / "plugin" / ".git").mkdir(parents=True)
    return tmp_path


def test_a_copy_is_written_with_its_source_and_hash(workspace):
    both = [sync_site.TARGET, sync_site.LOCK]
    assert sync_site.sync(workspace, "plugin", "abc") == both
    assert not (workspace / "plugin" / sync_site.TARGET).exists()

    assert sync_site.sync(workspace, "plugin", "abc", write=True) == both
    copy = (workspace / "plugin" / sync_site.TARGET).read_bytes()
    lock = json.loads((workspace / "plugin" / sync_site.LOCK).read_text())
    assert lock["commit"] == "abc"
    entry = lock["files"][sync_site.TARGET]
    assert entry["sha256_lf"] == hashlib.sha256(copy).hexdigest()
    assert sync_site.sync(workspace, "plugin", "abc") == []


def test_line_endings_are_no_difference_but_an_edit_is(workspace):
    sync_site.sync(workspace, "plugin", "abc", write=True)
    path = workspace / "plugin" / sync_site.TARGET
    path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
    assert sync_site.sync(workspace, "plugin", "abc") == []
    path.write_bytes(path.read_bytes() + b"a { color: red; }")
    assert sync_site.sync(workspace, "plugin", "abc") == [sync_site.TARGET]


def test_only_a_repository_in_the_workspace_is_written(workspace):
    with pytest.raises(ValueError):
        sync_site.sync(workspace, "../plugin", "abc", write=True)
    with pytest.raises(FileNotFoundError):
        sync_site.sync(workspace, "missing", "abc", write=True)


def test_the_consumer_list_is_sorted_and_unique():
    names = json.loads((ROOT / "site/consumers.json").read_text(encoding="utf-8"))
    assert names == sorted(set(names))
