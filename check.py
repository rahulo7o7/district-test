"""Can this machine read District showtimes with a plain request?"""
import json, os, re, subprocess, sys
from datetime import datetime, timedelta, timezone

MOVIE_URL = "https://www.district.in/movies/dune-part-three-movie-tickets-in-chennai-MV207332"
CINEMA_ID, FORMAT = 1022274, "IMAX 2D"  # PVR Palazzo
UA = "Mozilla/5.0 (Linux; Android 14) Chrome/124.0 Mobile Safari/537.36"

ist = timezone(timedelta(hours=5, minutes=30))
date = os.environ.get("DATE") or (datetime.now(ist) + timedelta(days=1)).strftime("%Y-%m-%d")

r = subprocess.run(
    ["curl", "-sL", "--compressed", "--max-time", "60", "-A", UA,
     "-w", "\n%{http_code}", f"{MOVIE_URL}?fromdate={date}"],
    capture_output=True, text=True)
html, _, status = r.stdout.rpartition("\n")
print(f"date={date} status={status} size={len(html)}")

m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, re.S)
if status != "200" or not m:
    sys.exit("FAIL: blocked or unexpected page")

def find(o):
    if isinstance(o, dict):
        if "movieSessions" in o:
            return o["movieSessions"]
        o = list(o.values())
    if isinstance(o, list):
        for v in o:
            found = find(v)
            if found is not None:
                return found

sessions = find(json.loads(m.group(1)))
if sessions is None:
    sys.exit("FAIL: page loaded but has no show data")

cinemas = [c for k, v in sessions.items() if k.endswith(date)
           for c in v.get("arrangedSessions", [])]
shows = [s["showTimeText"] for c in cinemas if c["entityCode"] == CINEMA_ID
         for s in c["sessions"] if s["showDate"] == date and s["scrnFmt"] == FORMAT]

print(f"cinemas listed: {len(cinemas)}")
print("Palazzo IMAX 2D:", f"OPEN {shows}" if shows else "not open")
print("PASS: GitHub can read District")
