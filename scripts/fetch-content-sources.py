"""Fetch pinned, permissively licensed educational source data, without running it."""

import hashlib
import io
import json
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1] / "data" / "import-cache"
SOURCES = [
    ("yosupo06/library-checker-problems", "master"),
    ("exercism/problem-specifications", "main"),
    ("exercism/python", "main"),
]


def fetch(url):
    with urlopen(Request(url, headers={"User-Agent": "CSForge-content-import/0.3"}), timeout=90) as response:
        data = response.read(100_000_001)
    if len(data) > 100_000_000:
        raise ValueError("Source archive exceeds the import limit")
    return data


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    for repo, branch in SOURCES:
        dest = ROOT / repo.replace("/", "--")
        if (dest / "SOURCE.json").exists():
            print(repo, "cached")
            continue
        commit = json.loads(fetch(f"https://api.github.com/repos/{repo}/commits/{branch}"))["sha"]
        raw = fetch(f"https://codeload.github.com/{repo}/zip/{commit}")
        with ZipFile(io.BytesIO(raw)) as archive:
            if sum(item.file_size for item in archive.infolist()) > 250_000_000:
                raise ValueError("Archive expands beyond the import limit")
            count = 0
            for entry in archive.infolist():
                if entry.is_dir():
                    continue
                parts = Path(entry.filename).parts[1:]
                if not parts:
                    continue
                target = dest.joinpath(*parts).resolve()
                if not target.is_relative_to(dest.resolve()):
                    raise ValueError("Unsafe archive path")
                if target.suffix not in {
                    ".md",
                    ".py",
                    ".cpp",
                    ".h",
                    ".hpp",
                    ".json",
                    ".toml",
                    ".in",
                    ".out",
                    ".txt",
                    ".yml",
                    ".yaml",
                } and not target.name.startswith(("LICENSE", "NOTICE", "COPYING")):
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(archive.read(entry))
                count += 1
        (dest / "SOURCE.json").write_text(
            json.dumps(
                {
                    "repository": repo,
                    "commit": commit,
                    "archive_sha256": hashlib.sha256(raw).hexdigest(),
                    "files": count,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        print(repo, commit, count, "text files")


if __name__ == "__main__":
    main()
