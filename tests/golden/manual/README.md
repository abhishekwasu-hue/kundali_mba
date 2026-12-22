# Hand-verified charts (Jagannatha Hora)

The owner fills this folder. Each `*.json` file is one chart checked by hand; `pytest engine` picks it up by itself.
While the folder has no JSON file, the check is skipped.

## Format

```json
{
  "source": "Jagannatha Hora 8.0, checked by <who> on <date>",
  "input": {"date": "1989-03-23", "time": "07:45", "lat": 18.5204, "lon": 73.8567, "offset": 330},
  "expected": {
    "shadbala_total": {"sun": 0, "moon": 0, "mars": 0, "mercury": 0, "jupiter": 0, "venus": 0, "saturn": 0}
  }
}
```

The zeros only show the format: type the numbers Jagannatha Hora gives, and leave out any planet you did not check.

| Field | Meaning |
|---|---|
| `input.date`, `input.time` | birth date `YYYY-MM-DD` and local clock time `HH:MM` (24 hour) |
| `input.lat`, `input.lon` | degrees; north and east positive |
| `input.offset` | optional: minutes east of UTC that Jagannatha Hora used (IST = 330). Set it, so both use one time |
| `expected.shadbala_total` | total Shadbala in **virupas** (shashtiamsas). If you read rupas, multiply by 60 |

Set Jagannatha Hora to Lahiri ayanamsa and mean nodes, the engine defaults. Totals must agree within **2 %**.

The same files may also carry other checked values, with the keys used in `../oracle/*.json`: `longitudes`,
`vargas`, `sav_by_sign`, `bav`. Signs are numbered from 0 = Aries.
