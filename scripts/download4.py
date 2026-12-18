"""Download the energy-cost, forest-plan and library files used by the map's newer layers.

Files (all public):
  03  Boston Urban Forest Plan: heat-event hours and low-canopy layers, data dictionary (Analyze Boston)
  11  DOE LEAD Tool 2022 update, Massachusetts tract file and data dictionary (OpenEI)
  12  Boston Public Library locations (Analyze Boston)
  13  Cambridge Public Library locations (Cambridge open data)

A file that is already in data_raw is not downloaded again; it is only hashed and recorded in
data_raw/manifest.json. Honest client name; no workarounds if a server refuses. (The Analyze Boston
files returned HTTP 403 to the default Python client name in October 2026 and downloaded fine with this one.)
"""
import datetime
import hashlib
import json
import urllib.request
from pathlib import Path

RAW = Path(__file__).resolve().parents[1] / "data_raw"
H = {"User-Agent": "DBbun-BostonHeatShield (github.com/DBbun/BostonHeatShield)"}
FOREST = "https://data.boston.gov/dataset/c8c042fb-fa02-4662-a523-593c21bb3b87/resource"
FILES = [
    ("03_urban_forest_priority_zones.geojson", f"{FOREST}/41bb1f69-18a8-4016-bd82-37267abea881/download/priority_zones.geojson"),
    ("03_urban_forest_ej_tracts.geojson", f"{FOREST}/37163833-9fc4-4a83-a2ec-7250e4313467/download/priority_zone_indicators_priority_ej_census_tracts.geojson"),
    ("03_urban_forest_heat_event_hours.geojson", f"{FOREST}/b6ed8b78-0778-4689-aeaa-dd640fc8d6cc/download/priority_zone_indicators_priority_heat_event_hours_.geojson"),
    ("03_urban_forest_low_canopy_tracts.geojson", f"{FOREST}/53e1312d-aded-42c6-96f0-7f257f3c914d/download/priority_zone_indicators_priority_low_canopy_census_tracts.geojson"),
    ("03_urban_forest_datadictionary.xlsx", f"{FOREST}/58d4715d-29ca-4cb2-be79-1a329c74e0a5/download/datadictionary.xlsx"),
    ("11_lead2022_ma.zip", "https://data.openei.org/files/6219/MA-2022-LEAD-data.zip"),
    ("11_lead2022_data_dictionary.xlsx", "https://data.openei.org/files/6219/Data%20Dictionary%202022.xlsx"),
    ("12_boston_public_libraries.geojson", "https://data.boston.gov/dataset/552df2e4-0db0-4fd6-b20f-4535695f17a4/resource/ad99c2c2-bcdd-4764-af15-786b8c8a3556/download/public_libraries.geojson"),
    ("13_cambridge_libraries.json", "https://data.cambridgema.gov/resource/d4vz-292e.json?$limit=100"),
]

man_path = RAW / "manifest.json"
man = json.loads(man_path.read_text())
for name, url in FILES:
    path = RAW / name
    try:
        if not path.exists():
            path.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=600).read())
        data = path.read_bytes()
        entry = dict(file=name, url=url, bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                     downloaded=datetime.datetime.fromtimestamp(path.stat().st_mtime).isoformat(timespec="seconds"),
                     status="ok")
    except Exception as e:  # record the failure and go on
        entry = dict(file=name, url=url, status=f"FAILED: {e}")
    man = [m for m in man if m["file"] != name] + [entry]
    print(entry["status"], name, entry.get("bytes", ""))
man_path.write_text(json.dumps(man, indent=1))
