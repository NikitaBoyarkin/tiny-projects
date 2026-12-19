# Источник данных

- **URL:** https://api.worldbank.org/v2/country/RUS;USA/indicator/FP.CPI.TOTL?format=json&per_page=60&date=2014:2024
- **Дата снятия:** 2026-12-20 (`lastupdated` API — 2026-12-16; ряд заканчивается 2024 годом)
- **Способ сбора:** JSON-ответ API Всемирного банка сведён в CSV с точностью 6 знаков: `year, cpi_rus, cpi_usa`
- **Файл в `data/`:** `wb_cpi_rus_usa.csv` (sha256 `9d0565b52e1b8d128c3120dc20386fe066853c1039434df91c3cded9954515aa`)
- **Лицензия / условия:** открытые данные Всемирного банка (CC BY 4.0), API без ключа
