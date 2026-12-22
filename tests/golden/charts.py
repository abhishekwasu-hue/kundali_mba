"""Birth data of the golden charts: (id, date, time, place, lat, lon, expected UTC offset in minutes).

Fictional births chosen to spread over eras, latitudes, war time, city time, daylight saving time and lagnas close to a
sign border. The offsets are written by hand from the sources in engine/timezones.py, so they also test it.
"""

CITIES = {
    "kanyakumari": (8.0883, 77.5385), "thiruvananthapuram": (8.5241, 76.9366), "chennai": (13.0827, 80.2707),
    "bengaluru": (12.9716, 77.5946), "hyderabad": (17.3850, 78.4867), "pune": (18.5204, 73.8567),
    "mumbai": (19.0760, 72.8777), "nagpur": (21.1458, 79.0882), "ahmedabad": (23.0225, 72.5714),
    "kolkata": (22.5726, 88.3639), "patna": (25.5941, 85.1376), "jaipur": (26.9124, 75.7873),
    "delhi": (28.6139, 77.2090), "amritsar": (31.6340, 74.8723), "srinagar": (34.0837, 74.7973),
    "guwahati": (26.1445, 91.7362), "london": (51.5074, -0.1278), "new_york": (40.7128, -74.0060),
    "sydney": (-33.8688, 151.2093), "singapore": (1.3521, 103.8198), "nairobi": (-1.2921, 36.8219),
}  # fmt: skip
IST, WAR, BOMBAY, CALCUTTA, MADRAS = 330, 390, 291, 353 + 1 / 3, 321 + 1 / 6

_ROWS = [
    # first and last days of the supported range, and 1900 (before IST: Madras Time)
    ("1850-01-01", "00:30", "pune", MADRAS), ("1900-07-04", "12:00", "chennai", MADRAS),
    ("2149-12-31", "23:30", "delhi", IST),
    ("1906-02-11", "06:20", "nagpur", IST), ("1908-07-19", "23:45", "pune", IST),
    ("1911-12-12", "12:00", "delhi", IST), ("1915-03-03", "04:10", "chennai", IST),
    ("1919-09-28", "17:35", "jaipur", IST), ("1923-05-06", "09:05", "patna", IST),
    ("1926-11-30", "20:50", "srinagar", IST), ("1929-02-28", "02:30", "thiruvananthapuram", IST),
    ("1932-02-29", "14:15", "hyderabad", IST), ("1936-08-15", "05:55", "ahmedabad", IST),
    ("1939-10-02", "11:11", "bengaluru", IST),
    # Bombay and Calcutta city time
    ("1912-06-04", "08:30", "mumbai", BOMBAY), ("1931-01-17", "19:20", "mumbai", BOMBAY),
    ("1949-04-08", "03:40", "mumbai", BOMBAY), ("1909-10-25", "10:10", "kolkata", CALCUTTA),
    ("1934-05-14", "22:05", "kolkata", CALCUTTA),
    # Indian war time
    ("1942-09-01", "00:30", "pune", WAR), ("1943-01-23", "13:25", "kolkata", WAR),
    ("1943-11-07", "06:45", "mumbai", WAR), ("1944-06-21", "18:00", "delhi", WAR),
    ("1945-10-14", "23:30", "nagpur", WAR), ("1945-10-15", "00:30", "chennai", IST),
    ("1942-08-31", "23:30", "amritsar", IST),
    # Independent India
    ("1947-08-15", "00:00", "delhi", IST), ("1950-01-26", "10:18", "delhi", IST),
    ("1953-07-04", "16:40", "guwahati", IST), ("1956-10-14", "09:30", "nagpur", IST),
    ("1959-03-31", "21:15", "amritsar", IST), ("1962-02-04", "17:40", "hyderabad", IST),
    ("1965-12-05", "01:20", "kanyakumari", IST), ("1968-04-10", "12:35", "mumbai", IST),
    ("1971-08-23", "07:05", "kolkata", IST), ("1974-05-18", "08:05", "jaipur", IST),
    ("1977-11-12", "15:50", "bengaluru", IST), ("1980-02-16", "14:45", "chennai", IST),
    ("1983-06-25", "22:55", "ahmedabad", IST), ("1986-09-09", "05:15", "patna", IST),
    ("1989-03-23", "07:45", "pune", IST), ("1991-07-11", "13:30", "thiruvananthapuram", IST),
    ("1994-10-24", "06:10", "delhi", IST), ("1996-02-29", "23:59", "srinagar", IST),
    ("1999-08-11", "17:05", "nagpur", IST), ("2002-12-31", "00:01", "guwahati", IST),
    ("2005-04-14", "10:40", "hyderabad", IST), ("2009-07-22", "06:25", "patna", IST),
    ("2012-06-06", "18:45", "mumbai", IST), ("2016-02-29", "12:00", "pune", IST),
    ("2020-12-21", "19:30", "bengaluru", IST), ("2025-05-29", "03:15", "chennai", IST),
    # Abroad, summer and winter
    ("1961-07-01", "18:45", "london", 60), ("1984-12-20", "08:20", "london", 0),
    ("1969-07-20", "16:17", "new_york", -240), ("2001-01-09", "05:50", "new_york", -300),
    ("1988-01-26", "11:25", "sydney", 660), ("2014-06-15", "20:10", "sydney", 600),
    ("1965-08-09", "10:00", "singapore", 450), ("1990-03-02", "02:45", "singapore", 480),
    ("1963-12-12", "00:05", "nairobi", 180),
]  # fmt: skip
# Minutes chosen so that the lagna is within one degree of a sign border.
_BORDER = [
    ("1987-01-14", "pune", IST), ("1993-05-20", "delhi", IST), ("1978-09-03", "chennai", IST),
    ("2003-11-08", "kolkata", IST), ("1955-02-22", "london", 0), ("2018-08-30", "srinagar", IST),
]  # fmt: skip


def rows() -> list[dict]:
    import json
    from pathlib import Path

    out = []
    for d, t, city, offset in _ROWS:
        out.append({"id": f"{d}_{city}", "date": d, "time": t, "place": city, "offset": offset})
    border = json.loads((Path(__file__).parent / "border_times.json").read_text())
    for d, city, offset in _BORDER:
        key = f"{d}_{city}"
        out.append({"id": f"border_{key}", "date": d, "time": border[key], "place": city, "offset": offset})
    for row in out:
        row["lat"], row["lon"] = CITIES[row["place"]]
    return out
