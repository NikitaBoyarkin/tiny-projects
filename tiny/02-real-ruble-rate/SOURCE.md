# Источник данных

- **URL:** https://api.worldbank.org/v2/country/RUS/indicator/PA.NUS.FCRF?format=json&per_page=60&date=2014:2024 · https://api.worldbank.org/v2/country/RUS;USA/indicator/FP.CPI.TOTL?format=json&per_page=60&date=2014:2024
- **Дата снятия:** 2026-12-20 (`lastupdated` API — 2026-12-16; ряд заканчивается 2024 годом)
- **Способ сбора:** JSON-ответы API Всемирного банка сведены в CSV с точностью 6 знаков: `lcu_per_usd` и `cpi_*`
- **Файл в `data/`:** `wb_fx_rus.csv` (sha256 `ac8251409bf5d1d21199e2656e81e18520b1c19184ffac256fd1e722e4970fb8`), `wb_cpi_rus_usa.csv` (sha256 `9d0565b52e1b8d128c3120dc20386fe066853c1039434df91c3cded9954515aa`)
- **Лицензия / условия:** открытые данные Всемирного банка (CC BY 4.0), API без ключа
