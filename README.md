<div align="center">

# 🚗 Iran Market Data

### Daily open dataset of Iran car reference prices — JSON & CSV, updated every day

**قیمت روز خودروهای ایران، هر روز، به‌صورت داده‌ی باز**

[![Live dashboard](https://img.shields.io/badge/🌐_live_dashboard-GitHub_Pages-2ea44f)](https://beig-rules.github.io/iran-market-data/docs/)
[![Data license: CC BY 4.0](https://img.shields.io/badge/data_license-CC_BY_4.0-blue)](LICENSE-DATA)
[![Code license: MIT](https://img.shields.io/badge/code_license-MIT-yellow)](LICENSE)
[![Format](https://img.shields.io/badge/format-JSON_%2B_CSV-orange)](data/cars/)
[![Updated daily](https://img.shields.io/badge/updated-daily-brightgreen)](#update-cadence)

**[🌐 Live dashboard](https://beig-rules.github.io/iran-market-data/docs/)** ·
**[📥 latest.json](https://beig-rules.github.io/iran-market-data/data/cars/latest.json)** ·
**[📥 latest.csv](https://beig-rules.github.io/iran-market-data/data/cars/latest.csv)** ·
**[📐 schema.json](schema.json)**

</div>

---

Reference prices for **100+ Iranian and Chinese-assembled cars** (Iran Khodro,
Saipa, Modiran Khodro, Kerman Motor, Bahman Motor, Lamari, Changan, …),
published daily by [**@BazarKhodroRooz**](https://t.me/BazarKhodroRooz) on
Telegram and mirrored here as clean, machine-readable **JSON + CSV** — one
file per day, plus a stable `latest` endpoint you can build on.

No API key. No sign-up. Just fetch the file.

## ⚡ Quick start

```bash
# Today's prices, straight from the terminal
curl -s https://beig-rules.github.io/iran-market-data/data/cars/latest.json | head -40
```

```python
import requests

data = requests.get(
    "https://beig-rules.github.io/iran-market-data/data/cars/latest.json"
).json()

print(data["date"], data["count"], "cars")
for car in data["cars"][:3]:
    print(car["brand"], car["model"], f'{car["price_toman"]:,} Toman', car["trend"])
```

```python
# Or as a pandas DataFrame (CSV)
import pandas as pd

df = pd.read_csv("https://beig-rules.github.io/iran-market-data/data/cars/latest.csv")
print(df.sort_values("price_toman", ascending=False).head())
```

```js
// JavaScript / browser
const res = await fetch("https://beig-rules.github.io/iran-market-data/data/cars/latest.json");
const { date, count, cars } = await res.json();
console.log(date, count, cars[0]);
```

> The same files are also available via raw GitHub URLs, e.g.
> `https://raw.githubusercontent.com/Beig-Rules/iran-market-data/main/data/cars/latest.json`

## 📦 What's inside

```
data/cars/
├── latest.json          ← always the newest day (stable URL for your app)
├── latest.csv
├── 2026-12-15.json      ← one file per day, full history
├── 2026-12-15.csv
├── 2026-12-14.json
├── 2026-12-14.csv
└── …
schema.json              ← JSON Schema for the daily file
scripts/update.py        ← converts a day's prices into the public format
docs/index.html          ← the live Persian dashboard (GitHub Pages)
```

Each daily file looks like this:

```json
{
  "date": "2026-12-15",
  "currency": "toman",
  "publisher": "@BazarKhodroRooz",
  "count": 102,
  "cars": [
    {
      "brand": "ایران‌خودرو",
      "model": "پژو ۲۰۷ اتوماتیک TU۵P",
      "variant": "اتوماتیک",
      "year": 1405,
      "color": "سفید",
      "price_toman": 4515000000,
      "trend": "up",
      "change_day_toman": 35000000,
      "change_day_pct": 0.78
    }
  ]
}
```

## 📖 Data dictionary

| Field | Type | Description |
|---|---|---|
| `date` | string | Dataset date, Gregorian `YYYY-MM-DD` |
| `currency` | string | Always `"toman"` — all prices are in Iranian Toman |
| `publisher` | string | Publisher of the daily reference prices |
| `count` | integer | Number of car records (equals `cars.length`) |
| `cars[].brand` | string | Brand / manufacturer group, in Persian (ایران‌خودرو, سایپا, …) |
| `cars[].model` | string | Model and trim name as published, in Persian |
| `cars[].variant` | string \| null | Gearbox / powertrain (اتوماتیک, دنده‌ای, هیبرید, برقی, …), `null` when not applicable |
| `cars[].year` | integer \| null | Model year as published: Jalali (1404, 1405) for domestic models, Gregorian (2024–2026) for imports |
| `cars[].color` | string \| null | Reference color the price applies to (currently سفید / white) |
| `cars[].price_toman` | integer | Reference price in **Toman** |
| `cars[].trend` | `"up"` \| `"down"` \| `"flat"` | Direction versus the previous published day |
| `cars[].change_day_toman` | integer \| null | Exact day change in Toman; `null` if the car wasn't in the previous day's file |
| `cars[].change_day_pct` | number \| null | Day change in percent (2 decimals); `null` together with `change_day_toman` |

The CSV files carry the same columns, one car per row. The formal contract is
[`schema.json`](schema.json) (JSON Schema draft 2020-12).

## 🗓️ Update cadence

A new file is published for each daily edition of
[@BazarKhodroRooz](https://t.me/BazarKhodroRooz) (Tehran time). `latest.json` /
`latest.csv` always point at the newest published day, so integrations never
need to change URLs. History is kept forever — pick any date file to
time-travel.

> **Freshness check:** `latest` means "newest published", not necessarily
> "today" — publication can lag. Always read the `date` field inside
> `latest.json` (or the date file name) and compare it with the current
> Tehran date before treating the prices as today's.

| Date | Cars |
|---|---|
| 2026-12-15 | 102 |
| 2026-12-14 | 103 |
| 2026-12-13 | 106 |

Coverage: 11 brand groups — ایران‌خودرو، سایپا، مدیران خودرو (فونیکس / ام‌وی‌ام / اکستریم)،
کرمان موتور (کی‌ام‌سی / جک)، بهمن موتور (فیدلیتی / دیگنیتی / رسپکت)، فردا موتورز، لاماری،
هایما و فوتون، چانگان و سیتروئن، تیگارد و بیجینگ، لوکانو و سایر مونتاژی‌ها.

## 🛠️ Build ideas

- 📈 Price-history charts and alerts (Telegram / Discord bots)
- 🔍 A car-price search site or app for the Iranian market
- 🤖 ML features: daily returns, volatility, brand indices
- 📰 Embeddable "price of the day" widgets

Built something with it? Open an issue or PR and we'll link it here.
A ⭐ star helps other developers discover the dataset.

## ⚠️ Disclaimer

These are **reference prices** for information only — not offers to buy or
sell, and not financial advice. Always confirm the actual transaction price
before any deal.

## 📄 License

- **Data** (`data/`): [Creative Commons Attribution 4.0 (CC BY 4.0)](LICENSE-DATA) —
  use it anywhere, even commercially, with attribution:
  *"Iran Market Data — daily car reference prices by [Beig-Rules](https://github.com/Beig-Rules) via @BazarKhodroRooz, CC BY 4.0"*
- **Code** (`scripts/`, `docs/`): [MIT](LICENSE)

---

<div dir="rtl" lang="fa">

## 🇮🇷 به فارسی

**داده‌ی باز قیمت روز خودرو در ایران** — هر روز قیمت مرجع بیش از ۱۰۰ خودروی
ایرانی و مونتاژی (ایران‌خودرو، سایپا، مدیران خودرو، کرمان موتور، بهمن موتور،
لاماری، چانگان و …) که در کانال تلگرام
[**«قیمت روز خودرو | مرجع بازار»**](https://t.me/BazarKhodroRooz) منتشر می‌شود،
اینجا به‌صورت فایل‌های تمیز **JSON و CSV** قرار می‌گیرد.

- 📥 آخرین قیمت‌ها: [`latest.json`](https://beig-rules.github.io/iran-market-data/data/cars/latest.json) و [`latest.csv`](https://beig-rules.github.io/iran-market-data/data/cars/latest.csv) — بدون نیاز به کلید API یا ثبت‌نام
- 🌐 [داشبورد زنده‌ی قیمت‌ها](https://beig-rules.github.io/iran-market-data/docs/) — جدول قابل جست‌وجو و فیلتر بر اساس برند
- 🗓️ به‌روزرسانی روزانه؛ تاریخچه‌ی همه‌ی روزها در پوشه‌ی `data/cars/` نگه داشته می‌شود
- 💰 همه‌ی قیمت‌ها به **تومان** هستند و تغییر روزانه (مبلغ و درصد) هم برای هر خودرو ثبت می‌شود
- 📄 استفاده از داده آزاد است (CC BY 4.0) — فقط منبع را ذکر کنید

قیمت‌ها «مرجع» هستند و برای اطلاع‌رسانی منتشر می‌شوند؛ پیش از هر معامله،
قیمت واقعی را حتماً بررسی کنید.

اگر این داده برایتان مفید بود، با یک ⭐ ستاره به دیده‌شدنش کمک کنید.

</div>

---

© 2026 [Beig-Rules](https://github.com/Beig-Rules) — follow for more Persian/RTL and local-first tools ⭐

<div dir="rtl" lang="fa">

ساخته‌ی [Beig-Rules](https://github.com/Beig-Rules) — برای ابزارهای فارسی/راست‌به‌چپ و لوکال‌فرست بیشتر، دنبالم کنید ⭐

</div>
