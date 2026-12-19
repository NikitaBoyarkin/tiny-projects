#!/usr/bin/env python3
"""Насколько сильнее выросли цены в России, чем в США, за 2014–2024 годы?

Офлайн, детерминированно: читает data/wb_cpi_rus_usa.csv (World Bank API, ИПЦ)
и пишет answer.json.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read_csv(name: str) -> dict[int, dict[str, float]]:
    with (HERE / "data" / name).open(encoding="utf-8") as f:
        return {
            int(row["year"]): {
                k: float(v) for k, v in row.items() if k != "year" and v != ""
            }
            for row in csv.DictReader(f)
        }


def pct(value: float) -> str:
    return f"{value:.1f}".replace(".", ",") + "%"


def main() -> None:
    cpi = read_csv("wb_cpi_rus_usa.csv")
    first, last = min(cpi), max(cpi)

    ru_mult = cpi[last]["cpi_rus"] / cpi[first]["cpi_rus"]
    us_mult = cpi[last]["cpi_usa"] / cpi[first]["cpi_usa"]
    ru_growth = (ru_mult - 1) * 100
    us_growth = (us_mult - 1) * 100
    ratio = ru_mult / us_mult

    ratio_text = f"{ratio:.1f}".replace(".", ",")
    ratio_en = f"{ratio:.1f}"
    payload = {
        "id": HERE.name,
        "question": {
            "ru": "Насколько сильнее выросли цены в России, чем в США, за 2014–2024 годы?",
            "en": "How much faster did prices rise in Russia than in the United States over 2014–2024?",
        },
        "answer": {
            "ru": (
                f"Цены в России выросли на {pct(ru_growth)}, в США — на {pct(us_growth)} — "
                f"в {ratio_text} раза сильнее."
            ),
            "en": (
                f"Prices rose {pct(ru_growth)} in Russia and {pct(us_growth)} in the United States — "
                f"{ratio_en} times faster."
            ),
        },
        "display": pct(ru_growth),
        "value": round(ru_growth, 2),
        "unit": "%",
        "as_of": f"{last}-12-31",
    }
    (HERE / "answer.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
