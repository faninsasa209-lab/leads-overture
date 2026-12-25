"""Venues without a website from Overture Maps -> leads.csv"""
import csv, datetime, json, re, subprocess, sys
from urllib.parse import quote

BBOX = "29.7,47.7,33.9,49.3"  # around Kirovohrad oblast
TYPES = re.compile(r"cafe|coffee|restaurant|bakery|pastry|confection|pizz|fast_food|beauty|hair|barber|nail|dent", re.I)

def safe(v):
    v = str(v or "")
    return "'" + v if v[:1] in ("=", "+", "-", "@") else v

def to_row(f):
    p = f.get("properties") or {}
    name = (p.get("names") or {}).get("primary")
    cat = ((p.get("taxonomy") or {}).get("primary") or (p.get("categories") or {}).get("primary") or p.get("basic_category") or "")
    if not name or p.get("brand") or not TYPES.search(cat):
        return None
    if [s for s in (p.get("websites") or []) if not re.search(r"facebook\.com|instagram\.com", s)]:
        return None
    social = (p.get("socials") or p.get("websites") or [""])[0]
    phone = (p.get("phones") or [""])[0]
    addr = (p.get("addresses") or [{}])[0]
    city = addr.get("locality") or ""
    lon, lat = f["geometry"]["coordinates"][:2]
    link = "https://www.google.com/maps/search/?api=1&query=" + quote(name + " " + (city or str(lat) + "," + str(lon)))
    return [datetime.date.today().isoformat(), "новое", safe(name), cat, "UA-35 (примерно)", safe(city), safe(addr.get("freeform")), safe(phone), safe(social), link, "", "overture/" + str(f.get("id") or p.get("id"))]

subprocess.run([sys.executable, "-m", "overturemaps", "download", "--bbox=" + BBOX, "-f", "geojson", "--type=place", "-o", "places.geojson"], check=True)
with open("places.geojson", encoding="utf-8") as fh:
    rows = [r for r in map(to_row, json.load(fh)["features"]) if r]
rows.sort(key=lambda r: not r[7])
if not rows:
    sys.exit("no rows found")
with open("leads.csv", "w", newline="", encoding="utf-8") as fh:
    csv.writer(fh).writerows(rows)
print("found", len(rows))
