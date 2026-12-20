"""Adrešu ģeokodēšana ar OpenStreetMap Nominatim (bezmaksas, bez atslēgas).

Politika: ne vairāk kā 1 pieprasījums sekundē, derīgs User-Agent. Rezultāts tiek saglabāts datubāzē,
tātad katra adrese tiek meklēta tikai vienreiz.
"""
import json
import time
import urllib.parse
import urllib.request

UA = "vakances-kursa-darbs/1.0"
ENDPOINT = "https://nominatim.openstreetmap.org/search"


def _search(q: str):
    url = ENDPOINT + "?" + urllib.parse.urlencode(
        {"format": "json", "limit": 1, "countrycode": "lv", "q": q}
    )
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if data:
        return float(data[0]["lat"]), float(data[0]["lon"])
    return None


def geocode_vieta(vieta: str):
    """Atgriež (lat, lng, precizitāte) vai None, ja nav atrasts.

    precizitāte: 'adrese' — atrasta pilna adrese; 'apvidus' — atrasta tikai pilsēta/novads.
    Izmet izņēmumu, ja serviss nav sasniedzams (tad saglabāt rezultātu nevajag).
    """
    parts = [p.strip() for p in (vieta or "").split(",") if p.strip()]
    if not parts:
        return None

    res = _search(", ".join(parts) + ", Latvia")
    if res:
        return res[0], res[1], "adrese"

    # Rezerve: tikai pilsēta/novads (pirmais elements pēc ielas). Nominatim labāk atrod vienkāršu nosaukumu.
    fallbacks = []
    if len(parts) > 1:
        fallbacks.append(parts[1])
        if len(parts) > 2:
            fallbacks.append(", ".join(parts[1:]))
    for q in fallbacks:
        time.sleep(1)  # Nominatim politika: 1 pieprasījums sekundē
        res = _search(q + ", Latvia")
        if res:
            return res[0], res[1], "apvidus"
    return None
