"""Create a full source archive and online SQLite snapshot without a Git commit."""

import argparse
import hashlib
import json
import re
import sqlite3
import sys
import zipfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from backend.app.database.session import engine  # noqa:E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", required=True)
    args = parser.parse_args()
    assert re.fullmatch(r"[a-z0-9][a-z0-9-]{0,79}", args.name), "Use a bounded simple checkpoint name"
    assert engine.url.get_backend_name() == "sqlite"
    database = Path(engine.url.database).resolve()
    database.relative_to(ROOT)
    assert database.is_file()
    now = datetime.now(ZoneInfo("Asia/Kolkata"))
    directory = ROOT / "data/local/checkpoints" / (args.name + "-" + now.strftime("%Y%m%d-%H%M%S-%f"))
    directory.mkdir(parents=True, exist_ok=False)
    snapshot, archive = directory / "database.db", directory / "source.zip"
    with sqlite3.connect(database) as current, sqlite3.connect(snapshot) as saved:
        current.backup(saved)
        assert saved.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert not saved.execute("PRAGMA foreign_key_check").fetchall()
    progress_path = ROOT / "docs/EXECUTION_PROGRESS.json"
    progress = json.loads(progress_path.read_text(encoding="utf-8"))
    batch = next(b for b in progress["batches"] if b["id"] == args.name)
    assert all(v for k, v in batch["checklist"].items() if k != "recoverable_checkpoint"), (
        "Batch verification is not finished"
    )
    batch["checkpoint"] = {
        "created_at": now.isoformat(),
        "source_archive": str(archive.relative_to(ROOT)),
        "database_snapshot": str(snapshot.relative_to(ROOT)),
    }
    batch["checklist"]["recoverable_checkpoint"] = True
    batch["status"] = "completed"
    progress_text = json.dumps(progress, indent=2) + "\n"
    roots = [
        "backend",
        "execution",
        "frontend/src",
        "frontend/public",
        "tests",
        "scripts",
        "docs",
        "licenses",
        ".github",
    ]
    files = {
        path
        for name in roots
        for path in (ROOT / name).rglob("*")
        if path.is_file()
        and not path.is_symlink()
        and not (path.name.startswith(".env") and path.name != ".env.example")
        and not any(
            part in {"__pycache__", ".pytest_cache", ".ruff_cache", ".git", ".aws", ".codex", ".agents"}
            for part in path.parts
        )
        and path.suffix not in {".pyc", ".pyo"}
    }
    for name in [
        "README.md",
        "Start CSForge.cmd",
        "Stop CSForge.cmd",
        "NOTICE.md",
        "LICENSE",
        ".gitignore",
        ".gitattributes",
        ".dockerignore",
        ".env.example",
        "requirements.txt",
        "requirements-lock.txt",
        "pyproject.toml",
        "docker-compose.yml",
        "frontend/package.json",
        "frontend/package-lock.json",
        "frontend/tsconfig.json",
        "frontend/vite.config.ts",
        "frontend/tailwind.config.js",
        "frontend/postcss.config.js",
        "frontend/index.html",
    ]:
        path = ROOT / name
        if path.is_file():
            files.add(path)
    hashes = {}
    with zipfile.ZipFile(archive, "x", zipfile.ZIP_DEFLATED) as output:
        for path in sorted(files):
            path.resolve().relative_to(ROOT)
            name = path.relative_to(ROOT).as_posix()
            content = progress_text.encode() if path == progress_path else path.read_bytes()
            hashes[name] = hashlib.sha256(content).hexdigest()
            output.writestr(name, content)
        output.writestr("CHECKPOINT_MANIFEST.json", json.dumps(hashes, indent=2))
    report = {
        **batch["checkpoint"],
        "source_files": len(files),
        "source_sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
        "database_sha256": hashlib.sha256(snapshot.read_bytes()).hexdigest(),
        "results": batch["results"],
    }
    (directory / "checkpoint.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    # Interrupted archive writes leave the persistent completed marker pending.
    temporary = progress_path.with_suffix(".checkpoint.tmp")
    temporary.write_text(progress_text, encoding="utf-8")
    temporary.replace(progress_path)
    print(json.dumps({k: v for k, v in report.items() if k != "results"}, indent=2))


if __name__ == "__main__":
    main()
