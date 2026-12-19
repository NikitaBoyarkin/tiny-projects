#!/usr/bin/env python3
"""Считает ответ и пишет answer.json рядом с собой.

Запуск из папки ответа (или гейтом `make check`):
    python answer.py

Правила: офлайн, детерминированно (повторный запуск не меняет байты answer.json),
данные — только из соседней папки data/.
"""

from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def compute() -> dict:
    """TODO: посчитать по снимку из data/ и вернуть контракт answer.json."""
    raise NotImplementedError("заполни compute(): см. контракт в ../README.md")


def main() -> None:
    payload = compute()
    (HERE / "answer.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
