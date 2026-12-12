# Lyric Scaffold

Offline, single-file lyric worksheet generator. Pick a song form, mood, theme, and
style — get a full line map (section order, rhyme tags, syllable targets) with seeded
lines, edit anything in place, and export a Suno-ready sheet. No network, no account,
works by double-clicking the file in any modern browser.

## Try it

- **Live site:** https://sumdumbs.github.io/lyric-scaffold/
- **Offline:** download [`lyric_scaffold.html`](lyric_scaffold.html) (or `index.html`) and open it in a browser.

## Build

The tool is one self-contained HTML file generated from the template + database:

```
python rebuild.py
```

produces `lyric_scaffold.html` **and** `index.html` (identical — `index.html` is what
GitHub Pages serves). After a rebuild, commit and push to publish the update.

## Structure

| File | Role |
| --- | --- |
| `scaffold_template.html` | All tool code; `__DBJSON__` / `__BUILD__` placeholders |
| `database.json` | Song forms, levels, moods/themes/styles, seed + word banks |
| `rebuild.py` | Builds the standalone HTML from the two above |
| `lyric_scaffold.html` | The deliverable (offline copy) |
| `index.html` | Same thing, served as the site root |
| `_scaffold_sample.js` | Prints a demo worksheet + Suno sheet to stdout |
| `_scaffold_test.js` | Test suite (needs jsdom; see the path note inside) |
| `_expand_banks.py` | One-shot content-expansion script (idempotent) |
