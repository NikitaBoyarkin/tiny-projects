#!/usr/bin/env python3
"""Generate manifest.json from tiny/*/answer.json — the single source for the site hub.

Run from anywhere:
    python scripts/build_manifest.py          # rewrite manifest.json
    python scripts/build_manifest.py --check  # exit 1 if manifest.json is stale or invalid
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TINY = ROOT / "tiny"
MANIFEST = ROOT / "manifest.json"

REQUIRED = ("id", "question", "answer", "display", "value", "unit", "as_of")


def answer_dirs() -> list[Path]:
    if not TINY.is_dir():
        return []
    return sorted(
        p for p in TINY.iterdir() if p.is_dir() and not p.name.startswith((".", "_"))
    )


def build_payload() -> tuple[dict, list[str]]:
    """Collect manifest entries from answer.json files; return (payload, errors)."""
    errors: list[str] = []
    answers: list[dict] = []
    for d in answer_dirs():
        aj = d / "answer.json"
        if not aj.is_file():
            errors.append(f"{d.name}: missing answer.json")
            continue
        try:
            data = json.loads(aj.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{d.name}: answer.json is not valid JSON ({exc})")
            continue
        if not isinstance(data, dict):
            errors.append(f"{d.name}: answer.json must be a JSON object")
            continue
        missing = [k for k in REQUIRED if k not in data]
        if missing:
            errors.append(f"{d.name}: answer.json missing {', '.join(missing)}")
            continue
        if data["id"] != d.name:
            errors.append(
                f"{d.name}: answer.json id {data['id']!r} != folder name {d.name!r}"
            )
            continue
        answers.append(
            {
                "id": data["id"],
                "path": f"tiny/{d.name}",
                "question": data["question"],
                "answer": data["answer"],
                "display": data["display"],
                "value": data["value"],
                "unit": data["unit"],
                "as_of": data["as_of"],
            }
        )
    answers.sort(key=lambda a: a["id"])
    return {"version": 1, "answers": answers}, errors


def render(payload: dict) -> str:
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--check",
        action="store_true",
        help="do not write; exit 1 if manifest.json is stale or answer.json invalid",
    )
    args = parser.parse_args(argv)

    payload, errors = build_payload()
    if errors:
        for e in errors:
            print(f"manifest: {e}")
        return 1

    rendered = render(payload)
    if args.check:
        current = MANIFEST.read_text(encoding="utf-8") if MANIFEST.is_file() else ""
        if current != rendered:
            print(
                "manifest: manifest.json is stale — run `python scripts/build_manifest.py`"
            )
            return 1
        print(f"manifest: OK ({len(payload['answers'])} answers, in sync)")
        return 0

    MANIFEST.write_text(rendered, encoding="utf-8")
    print(f"manifest: wrote {MANIFEST.name} ({len(payload['answers'])} answers)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
