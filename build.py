"""
Merges player_data.json into laliga-draft.html so the game is self-contained.
Run this after every export from collector.html.

Usage:
    python build.py
"""
import json, re

with open("player_data.json", encoding="utf-8") as f:
    scraped = json.load(f)

# Support both old flat format {club: seasons} and new {laliga: {club: seasons}, superlig: {club: seasons}}
if "laliga" in scraped or "superlig" in scraped:
    laliga_data  = scraped.get("laliga", {})
    superlig_data = scraped.get("superlig", {})
else:
    # Old flat format — treat everything as La Liga
    laliga_data  = scraped
    superlig_data = {}

with open("38-xi-draft.html", encoding="utf-8") as f:
    html = f.read()

# Strip any previous injections
html = re.sub(r'// ── INJECT START ──.*?// ── INJECT END ──\n', '', html, flags=re.DOTALL)

injection = (
    "// ── INJECT START ──\n"
    f"Object.entries({json.dumps(laliga_data, ensure_ascii=False)}).forEach(([club, seasons]) => {{ if (!DATA.laliga[club]) DATA.laliga[club] = {{}}; Object.assign(DATA.laliga[club], seasons); }});\n"
    f"Object.entries({json.dumps(superlig_data, ensure_ascii=False)}).forEach(([club, seasons]) => {{ if (!DATA.superlig[club]) DATA.superlig[club] = {{}}; Object.assign(DATA.superlig[club], seasons); }});\n"
    "// ── INJECT END ──\n"
)
html = html.replace("initSetup();", injection + "initSetup();")

with open("38-xi-draft.html", "w", encoding="utf-8") as f:
    f.write(html)

def count(data):
    seasons = sum(len(v) for v in data.values())
    players = sum(len(p) for c in data.values() for p in c.values())
    return len(data), seasons, players

lc, ls, lp = count(laliga_data)
sc, ss, sp = count(superlig_data)
print(f"✅ Done!")
print(f"  La Liga:   {lc} clubs, {ls} seasons, {lp} players")
print(f"  Süper Lig: {sc} clubs, {ss} seasons, {sp} players")
