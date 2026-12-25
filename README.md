# Get Up, Get Up, Get Outta Here Gone

The Yount League blog (WhatIfSports Hardball Dynasty), by Sam "No Spell Check" Willie and Pomeroy "Just the Numbers" James.

## How it works

- `content/posts/*.json`: one file per post, exported from the original Wix blog (Wix rich-content format).
- `content/site.json`: site name, categories, season tags, authors and navigation.
- `tools/build.py`: turns the posts into a static site in `docs/`. Run `python3 tools/build.py` from the repo root.
- `tools/shell.html`, `tools/assets/`: page template, styles and scripts.
- `docs/`: the published site, served by GitHub Pages.

Interactive tables are kept exactly as they were written for Wix: each one is saved as its own page next to its post and shown in an auto-sizing frame.
