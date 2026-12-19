# Источник данных

- **URL:** https://github.com/NikitaBoyarkin/vacancy-map (`public/assets/vacancies.json`, `public/assets/skills.json`) — снимок hh.ru
- **Дата снятия:** 2026-12-18 (поле `generated` в исходных файлах)
- **Способ сбора:** из снимка hh.ru проекта vacancy-map (658 вакансий, 219 с распознанными навыками) взят срез: вакансии, где заполнена рублёвая вилка (`mid`) и есть распознанный список навыков — 55 строк; поля `vacancy_id, company, salary_mid_rub, skills`, навыки через `;` по алфавиту
- **Файл в `data/`:** `vacancies_skills_salary.csv` (sha256 `7addf99b2db0177147d52f128f2251f9eabc4c474150376e2bf4fbe91ad1d12e`)
- **Исходные файлы (не коммитятся из-за размера):** `vacancies.json` sha256 `e2f3c8b2b9d0c56c1144855812cafa386bf7bc5c044e7d1b414cbbd50461dead`, `skills.json` sha256 `051630d4138151a102fe672e1ce699ba4192ff55cae0e4f74b7801774548bc74`
- **Лицензия / условия:** публичная выдача hh.ru; агрегаты, без персональных данных
