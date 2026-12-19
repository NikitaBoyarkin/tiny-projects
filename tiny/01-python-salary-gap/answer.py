#!/usr/bin/env python3
"""Насколько выше вилка аналитика в вакансиях, где упомянут Python?

Офлайн, детерминированно: читает data/vacancies_skills_salary.csv — срез
55 вакансий с вилкой и распознанными навыками из снимка hh.ru проекта
vacancy-map (2026-12-18) — и пишет answer.json.
"""

from __future__ import annotations

import csv
import json
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rub(value: float) -> str:
    return f"{value:,.0f}".replace(",", " ") + " ₽"


def pct(value: float) -> str:
    return f"{value:.0f}%"


def main() -> None:
    with (HERE / "data/vacancies_skills_salary.csv").open(encoding="utf-8") as f:
        rows = [
            {
                "company": r["company"],
                "salary": float(r["salary_mid_rub"]),
                "skills": r["skills"].split(";") if r["skills"] else [],
            }
            for r in csv.DictReader(f)
        ]

    py = [r["salary"] for r in rows if "Python" in r["skills"]]
    nopy = [r["salary"] for r in rows if "Python" not in r["skills"]]
    no_alabuga = [r for r in rows if "Алабуга" not in r["company"]]
    py_clean = [r["salary"] for r in no_alabuga if "Python" in r["skills"]]
    nopy_clean = [r["salary"] for r in no_alabuga if "Python" not in r["skills"]]

    med_py = statistics.median(py)
    med_nopy = statistics.median(nopy)
    med_py_clean = statistics.median(py_clean)
    med_nopy_clean = statistics.median(nopy_clean)
    ratio = med_py / med_nopy
    ratio_clean = med_py_clean / med_nopy_clean

    ratio_text = f"{ratio:.1f}".replace(".", ",")
    ratio_en = f"{ratio:.1f}"
    payload = {
        "id": HERE.name,
        "question": {
            "ru": "Насколько выше вилка аналитика в вакансиях, где упомянут Python?",
            "en": "How much higher is an analyst's salary range when Python is mentioned?",
        },
        "answer": {
            "ru": (
                f"В {ratio_text} раза выше: медиана {rub(med_py)} с Python против "
                f"{rub(med_nopy)} без него, но почти весь разрыв даёт одна компания — "
                f"без «Алабуги» {rub(med_py_clean)} против {rub(med_nopy_clean)}, "
                f"это всего +{pct((ratio_clean - 1) * 100)}."
            ),
            "en": (
                f"{ratio_en} times higher: the median is {rub(med_py)} with Python "
                f"versus {rub(med_nopy)} without it, but almost the whole gap comes "
                f"from one company — without Alabuga it is {rub(med_py_clean)} versus "
                f"{rub(med_nopy_clean)}, just +{pct((ratio_clean - 1) * 100)}."
            ),
        },
        "display": rub(med_py),
        "value": med_py,
        "unit": "₽",
        "as_of": "2026-12-18",
    }
    (HERE / "answer.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
