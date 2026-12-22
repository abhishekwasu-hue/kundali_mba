# Hand-verified charts (Jagannatha Hora)

Drop `*.json` files here; `pytest engine` picks them up automatically. Give only the values you checked:

```json
{
  "input": {"date": "1989-03-23", "time": "07:45", "lat": 18.5204, "lon": 73.8567},
  "expected": {
    "longitudes": {"lagna": 359.174, "sun": 338.72},
    "vargas": {"D9": {"lagna": 11}},
    "sav_by_sign": [31, 26, 24, 29, 29, 25, 21, 31, 26, 34, 33, 28]
  }
}
```

Signs are numbered from 0 = Aries. Allowed keys are the ones in `../oracle/*.json`. Optional in `input`: `offset`
(minutes east of UTC). The example above only shows the format; replace the numbers with your own.
