#!/usr/bin/env python3
"""Truth gate for tiny-projects — offline, deterministic, exit 0/1.

For every tiny/<id>/ folder:
  1. required files: README.md, answer.py, SOURCE.md, data/ (non-empty)
  2. runs `answer.py` (cwd = the folder) with the current interpreter
  3. answer.json must be valid and carry the contract fields
  4. answer.json must be deterministic: re-running answer.py changes no bytes
  5. README.md must contain question.ru, answer.ru and `display` verbatim
  6. SOURCE.md must be non-empty and cite a URL
  7. manifest.json must equal what scripts/build_manifest.py generates

Zero answers is allowed (the skeleton may be empty and green).

Run from anywhere:
    python scripts/check_tiny.py
"""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import date
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import build_manifest  # noqa: E402

STALE_DAYS = 183
TIMEOUT_S = 120


def _text(value: object) -> str | None:
    if isinstance(value, dict):
        ru = value.get("ru")
        return ru if isinstance(ru, str) and ru.strip() else None
    return None


def _non_hidden_files(folder: Path) -> list[Path]:
    if not folder.is_dir():
        return []
    return [
        p
        for p in folder.rglob("*")
        if p.is_file()
        and not any(part.startswith(".") for part in p.relative_to(folder).parts)
    ]


def check_answer(folder: Path) -> list[str]:
    errors: list[str] = []
    name = folder.name
    readme = folder / "README.md"
    script = folder / "answer.py"
    source = folder / "SOURCE.md"
    data = folder / "data"
    aj = folder / "answer.json"

    for label, path in (
        ("README.md", readme),
        ("answer.py", script),
        ("SOURCE.md", source),
    ):
        if not path.is_file():
            errors.append(f"{name}: missing {label}")
    if not data.is_dir() or not _non_hidden_files(data):
        errors.append(f"{name}: data/ is missing or empty")
    if errors:
        return errors

    # 2–4: run answer.py and require deterministic output.
    before = aj.read_bytes() if aj.is_file() else None
    try:
        proc = subprocess.run(
            [sys.executable, str(script)],
            cwd=folder,
            capture_output=True,
            text=True,
            timeout=TIMEOUT_S,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return [f"{name}: answer.py timed out after {TIMEOUT_S}s"]
    if proc.returncode != 0:
        tail = (proc.stderr or proc.stdout or "").strip().splitlines()[-3:]
        return [f"{name}: answer.py exited {proc.returncode}: {' | '.join(tail)}"]
    if not aj.is_file():
        return [f"{name}: answer.py did not write answer.json"]
    after = aj.read_bytes()
    if before != after:
        return [
            f"{name}: answer.json was stale or missing before the run — "
            f"re-run answer.py and commit the result"
        ]

    try:
        payload = json.loads(after.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        return [f"{name}: answer.json is not valid JSON ({exc})"]
    if not isinstance(payload, dict):
        return [f"{name}: answer.json must be a JSON object"]

    missing = [k for k in build_manifest.REQUIRED if k not in payload]
    if missing:
        return [f"{name}: answer.json missing {', '.join(missing)}"]
    if payload["id"] != name:
        errors.append(f"{name}: answer.json id {payload['id']!r} != folder name")
    question = _text(payload["question"])
    answer = _text(payload["answer"])
    display = payload["display"]
    if not question:
        errors.append(f"{name}: question.ru must be a non-empty string")
    if not answer:
        errors.append(f"{name}: answer.ru must be a non-empty string")
    if not isinstance(display, str) or not display.strip():
        errors.append(f"{name}: display must be a non-empty string")
        display = None
    if not isinstance(payload["value"], (int, float)) or isinstance(
        payload["value"], bool
    ):
        errors.append(f"{name}: value must be a number")
    if not isinstance(payload["unit"], str):
        errors.append(f"{name}: unit must be a string")
    as_of = payload["as_of"]
    try:
        as_of_date = date.fromisoformat(str(as_of))
    except ValueError:
        errors.append(f"{name}: as_of must be YYYY-MM-DD, got {as_of!r}")
        as_of_date = None

    # 5: README must carry the contract verbatim.
    readme_text = readme.read_text(encoding="utf-8")
    for label, needle in (
        ("question.ru", question),
        ("answer.ru", answer),
        ("display", display),
    ):
        if needle and needle not in readme_text:
            errors.append(
                f"{name}: README.md does not contain {label} verbatim ({needle!r})"
            )

    # 6: SOURCE.md must cite where the data came from.
    source_text = source.read_text(encoding="utf-8")
    if len(source_text.strip()) < 20 or "http" not in source_text:
        errors.append(f"{name}: SOURCE.md must be non-empty and cite a URL")

    # Soft: stale snapshot warning (does not fail the gate).
    if as_of_date is not None:
        age = (date.today() - as_of_date).days
        if age > STALE_DAYS:
            print(
                f"warning: {name}: snapshot as_of {as_of} is {age} days old (> {STALE_DAYS})"
            )

    return errors


def main() -> int:
    errors: list[str] = []
    folders = build_manifest.answer_dirs()
    for folder in folders:
        errors.extend(check_answer(folder))

    # 7: manifest must match the fresh generation.
    payload, manifest_errors = build_manifest.build_payload()
    errors.extend(f"manifest: {e}" for e in manifest_errors)
    if not manifest_errors:
        rendered = build_manifest.render(payload)
        current = (
            build_manifest.MANIFEST.read_text(encoding="utf-8")
            if build_manifest.MANIFEST.is_file()
            else ""
        )
        if current != rendered:
            errors.append(
                "manifest.json is stale — run `python scripts/build_manifest.py`"
            )
        # The site hub reads a copy of the manifest (ADR 0008); when the site
        # repo sits next to this one, keep the copy in sync.
        site_copy = (
            ROOT.parent
            / "NikitaBoyarkin.github.io"
            / "src"
            / "data"
            / "tiny-manifest.json"
        )
        if site_copy.is_file() and site_copy.read_text(encoding="utf-8") != rendered:
            errors.append(
                "site copy src/data/tiny-manifest.json is stale — "
                "copy manifest.json into the site repo and run `bun run tiny:hub`"
            )

    if errors:
        print(f"tiny: {len(errors)} error(s):")
        for e in errors:
            print(f"  - {e}")
        return 1

    print(f"tiny: OK ({len(folders)} answers, manifest in sync)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
