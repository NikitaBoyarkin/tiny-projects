#!/usr/bin/env python3
"""Насколько реально рубль ослаб к доллару за 2014–2024 годы?

Офлайн, детерминированно: читает data/wb_fx_rus.csv и data/wb_cpi_rus_usa.csv
(World Bank API, официальный курс и ИПЦ) и пишет answer.json.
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


def rub(value: float) -> str:
    return f"{value:.1f}".replace(".", ",")


def pct(value: float) -> str:
    return f"{value:.1f}".replace(".", ",") + "%"


def main() -> None:
    fx = read_csv("wb_fx_rus.csv")
    cpi = read_csv("wb_cpi_rus_usa.csv")

    first, last = min(fx), max(fx)
    fx0, fx1 = fx[first]["lcu_per_usd"], fx[last]["lcu_per_usd"]
    ru0, ru1 = cpi[first]["cpi_rus"], cpi[last]["cpi_rus"]
    us0, us1 = cpi[first]["cpi_usa"], cpi[last]["cpi_usa"]

    nominal_mult = fx1 / fx0
    nominal_drop = (1 - 1 / nominal_mult) * 100
    real_mult = nominal_mult * (us1 / us0) / (ru1 / ru0)
    real_drop = (1 - 1 / real_mult) * 100

    payload = {
        "id": HERE.name,
        "question": {
            "ru": "Насколько реально рубль ослаб к доллару за 2014–2024 годы?",
            "en": "How much has the ruble really weakened against the dollar over 2014–2024?",
        },
        "answer": {
            "ru": (
                f"С поправкой на инфляцию двух стран — на {pct(real_drop)}, "
                f"хотя номинально — на {pct(nominal_drop)}: "
                f"{rub(fx0)} → {rub(fx1)} ₽ за доллар."
            ),
            "en": (
                f"Adjusted for both countries' inflation — by {pct(real_drop)}, "
                f"though nominally by {pct(nominal_drop)}: "
                f"{rub(fx0)} → {rub(fx1)} ₽ per dollar."
            ),
        },
        "display": pct(real_drop),
        "value": round(real_drop, 2),
        "unit": "%",
        "as_of": f"{last}-12-31",
    }
    (HERE / "answer.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
