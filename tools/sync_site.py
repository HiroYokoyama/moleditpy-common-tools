"""Copy the plugin page stylesheet into the sibling plugin repositories."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "site/plugin-docs.css"
TARGET = "assets/css/plugin-docs.css"
LOCK = "scripts/site-css.lock.json"


def normalized(data):
    return data.replace(b"\r\n", b"\n")


def revision():
    """The commit that last changed the stylesheet, which must be committed."""
    if subprocess.check_output(
        ["git", "status", "--porcelain", "--", SOURCE], cwd=ROOT
    ):
        raise RuntimeError(f"Commit {SOURCE} before synchronizing consumers.")
    return subprocess.check_output(
        ["git", "log", "-1", "--format=%H", "--", SOURCE], cwd=ROOT, text=True
    ).strip()


def sync(workspace, name, commit, write=False):
    """Names of the files of consumer *name* that differ; written when *write*."""
    if Path(name).name != name:
        raise ValueError("Consumer name must be one repository directory.")
    root = workspace / name
    if not (root / ".git").exists():
        raise FileNotFoundError(root / ".git")
    data = normalized((ROOT / SOURCE).read_bytes())
    lock = {
        "repository": "HiroYokoyama/moleditpy-common-tools",
        "commit": commit,
        "files": {
            TARGET: {"source": SOURCE, "sha256_lf": hashlib.sha256(data).hexdigest()}
        },
    }
    desired = {TARGET: data, LOCK: (json.dumps(lock, indent=2) + "\n").encode()}
    different = []
    for relative, content in desired.items():
        path = root / relative
        if path.exists() and normalized(path.read_bytes()) == content:
            continue
        different.append(relative)
        if write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
    return different


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=ROOT.parent)
    parser.add_argument(
        "--repo", action="append", help="Limit synchronization to these consumer names."
    )
    parser.add_argument(
        "--write",
        action="store_true",
        help="Write updates; default only reports differences.",
    )
    args = parser.parse_args()
    names = json.loads((ROOT / "site/consumers.json").read_text(encoding="utf-8"))
    if args.repo and set(args.repo) - set(names):
        parser.error("Unknown consumer repository")
    commit = revision()
    dirty = False
    for name in args.repo or names:
        differences = sync(args.workspace.resolve(), name, commit, args.write)
        print(name + ": " + (", ".join(differences) if differences else "current"))
        dirty |= bool(differences)
    return int(dirty and not args.write)


if __name__ == "__main__":
    raise SystemExit(main())
