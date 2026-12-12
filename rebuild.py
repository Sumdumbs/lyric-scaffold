# rebuild.py — Lyric Scaffold build: template + minified DB -> lyric_scaffold.html
import json, time

with open("scaffold_template.html", encoding="utf-8") as f:
    t = f.read()
with open("database.json", encoding="utf-8") as f:
    db = f.read()
# minify + protect any "</" sequences inside DB strings
db_min = json.dumps(json.loads(db), separators=(",", ":")).replace("</", "<\\/")
assert "__DBJSON__" in t and "__BUILD__" in t, "placeholders missing — aborting"
t = t.replace("__DBJSON__", db_min).replace("__BUILD__", time.strftime("%Y-%m-%d %H:%M"))
with open("lyric_scaffold.html", "w", encoding="utf-8") as f:
    f.write(t)
with open("index.html", "w", encoding="utf-8") as f:
    f.write(t)
print("built lyric_scaffold.html + index.html:", len(t), "bytes")
