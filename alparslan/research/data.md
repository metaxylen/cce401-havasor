# Data: Open-Meteo

## Requests (Tested, 23 December 2026)
No API key. Same pattern for each city:

```
https://air-quality-api.open-meteo.com/v1/air-quality?latitude=39.93&longitude=32.86&start_date=2025-12-01&end_date=2026-11-30&hourly=pm2_5,pm10&timezone=Europe%2FIstanbul
https://archive-api.open-meteo.com/v1/archive?latitude=39.93&longitude=32.86&start_date=2025-12-01&end_date=2026-11-30&hourly=temperature_2m,precipitation,wind_speed_10m&timezone=Europe%2FIstanbul
```

Coordinates: Ankara 39.93, 32.86; İstanbul 41.01, 28.98; İzmir 38.42, 27.14.
Each request returned 8760 hourly rows from 2025-12-01 00:00 to 2026-11-30 23:00, with no empty values.

## Real values (PM in µg/m³)

| | Ankara | İstanbul | İzmir |
|---|---|---|---|
| PM2.5 mean, the year | 18.7 | 21.3 | 16.7 |
| PM10 mean, the year | 25.8 | 29.2 | 23.2 |
| Highest hourly PM2.5 | 159.7 | 202.5 | 90.4 |
| Worst month (PM2.5 mean) | Dec 2025, 40.5 | Dec 2025, 42.7 | Dec 2025, 29.1 |
| 15 Jan 2026 12:00, PM2.5 / PM10 | 13.0 / 17.5 | 17.4 / 22.9 | 20.1 / 25.7 |
| Same hour, °C / wind km/h | 2.9 / 10.8 | 9.7 / 15.8 | 11.8 / 5.1 |

The WHO long-term guideline for PM2.5 is 5 µg/m³ as an annual mean ([WHO Q&A](https://www.who.int/news-room/questions-and-answers/item/who-global-air-quality-guidelines), Read). All three estimates are more than three times that.

## Wind (Tested, be careful)
Daily means: correlation between wind speed and PM2.5 was -0.48 (Ankara), -0.57 (İstanbul), -0.52 (İzmir). Mean PM2.5 on the calmest third of days against the windiest third: 26.8 / 12.3, 34.0 / 11.8, 22.8 / 11.7.
This does not prove that wind cleans the air. Both series come from models, the pollution model uses weather as input, and season affects both.

## These are not station readings (Read)
The [air quality docs](https://open-meteo.com/en/docs/air-quality-api) say the data comes from the CAMS models: Europe at about 11 km, global at about 45 km. One value stands for a whole grid cell, not a street.
**Tested:** Turkey gets different values from `domains=cams_europe` and `cams_global` (Ankara, 15 Jan 12:00: 13.0 against 8.8), and the default used the European one for the five places I tried, including Van and Hakkari.
The docs give October 2023 as the start of the European forecast data and list a European reanalysis from 2013. A 2021 date returned a value; I did not check which dataset it came from.

## Terms and limits (Read)
- [Terms](https://open-meteo.com/en/terms): free for non-commercial use, under 10,000 calls a day, 5,000 an hour, 600 a minute, 300,000 a month. Data licence CC BY 4.0.
- [Pricing](https://open-meteo.com/en/pricing): a request longer than 2 weeks counts as several calls. By that rule one year for one city is about 26 calls (my calculation). So fetch once and store it.
- We must credit Open-Meteo and CAMS. The exact CAMS text is on the [docs page](https://open-meteo.com/en/docs/air-quality-api).

## Station data
[havaizleme.gov.tr](https://havaizleme.gov.tr/) redirected to `sim.csb.gov.tr/Services/AirQuality` when I requested it. I did not check whether data can be downloaded in bulk, so I have not compared model and stations.
