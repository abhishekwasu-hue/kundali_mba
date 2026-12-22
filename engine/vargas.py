"""Divisional charts by the Parashari methods, BPHS ch. 6-7. Signs are 0 = Aries."""

VARGAS = [1, 2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60]
# Trimsamsa: (upper degree, sign) for odd and even signs.
_D30_ODD = ((5, 0), (10, 10), (18, 8), (25, 2), (30, 6))
_D30_EVEN = ((5, 1), (12, 5), (20, 11), (25, 9), (30, 7))


def varga_sign(longitude: float, division: int) -> int:
    longitude %= 360
    sign, degree = int(longitude // 30), longitude % 30
    part = min(int(degree * division / 30), division - 1)
    odd = sign % 2 == 0  # Aries is the first, odd, sign
    mode = sign % 3  # 0 movable, 1 fixed, 2 dual
    match division:
        case 1:
            return sign
        case 2:  # Hora: Sun (Leo) and Moon (Cancer)
            return 4 if odd == (part == 0) else 3
        case 3:  # Drekkana: 1st, 5th, 9th
            return (sign + 4 * part) % 12
        case 4:  # Chaturthamsa: 1st, 4th, 7th, 10th
            return (sign + 3 * part) % 12
        case 7:  # Saptamsa: from the sign itself, or from the 7th
            return (sign + part + (0 if odd else 6)) % 12
        case 9:  # Navamsa: movable from itself, fixed from the 9th, dual from the 5th
            return (sign * 9 + part) % 12
        case 10:  # Dasamsa: from the sign itself, or from the 9th
            return (sign + part + (0 if odd else 8)) % 12
        case 12:
            return (sign + part) % 12
        case 16:  # Shodasamsa: Aries, Leo, Sagittarius
            return ((0, 4, 8)[mode] + part) % 12
        case 20:  # Vimsamsa: Aries, Sagittarius, Leo
            return ((0, 8, 4)[mode] + part) % 12
        case 24:  # Chaturvimsamsa: Leo, Cancer
            return ((4 if odd else 3) + part) % 12
        case 27:  # Saptavimsamsa: fire Aries, earth Cancer, air Libra, water Capricorn
            return (3 * (sign % 4) + part) % 12
        case 30:
            return next(s for limit, s in (_D30_ODD if odd else _D30_EVEN) if degree < limit)
        case 40:  # Khavedamsa: Aries, Libra
            return ((0 if odd else 6) + part) % 12
        case 45:  # Akshavedamsa: Aries, Leo, Sagittarius
            return ((0, 4, 8)[mode] + part) % 12
        case 60:  # Shashtiamsa: from the sign itself
            return (sign + part) % 12
    raise ValueError(f"unsupported division D{division}")


def all_vargas(longitudes: dict[str, float]) -> dict[str, dict[str, int]]:
    return {f"D{d}": {name: varga_sign(lon, d) for name, lon in longitudes.items()} for d in VARGAS}
