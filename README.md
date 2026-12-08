<p align="center"><img src="assets/logo.png" width="88" alt="deck-rebuild logo"></p>
<h1 align="center">deck-rebuild</h1>
<p align="center">Rebuilds an old deck in Paper, keeps every claim and number, and exports PDF and PPTX.</p>
<p align="center"><a href="https://github.com/mrigankad/deck-rebuild/releases"><img src="https://img.shields.io/github/v/release/mrigankad/deck-rebuild?color=111111&label=release" alt="release"></a> <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-111111" alt="MIT"></a> <img src="https://img.shields.io/badge/python-3.8%2B-111111?logo=python&logoColor=white" alt="python"> <img src="https://img.shields.io/badge/Claude%20Code-skill-111111?logo=anthropic&logoColor=white" alt="Claude Code skill"></p>
<p align="center"><img src="assets/hero.png" alt="deck-rebuild"></p>
## What it does
Restyle an existing .pptx deck in Paper, one 1920 x 1080 artboard per slide, keeping every claim and number, then export to PDF and PPTX with speaker notes. Fixes layout, type and density and gives each slide one idea. Use when the user says "rebuild this deck", "restyle the slides", "make this deck cleaner", "redo the PowerPoint", or "fix the density of these slides".

## How it works
1. **Dump the old deck.** Extract the text of every slide and its notes into `old.txt` using the format in `references/claim-inventory.md`. Use the stdlib snippet there when no PowerPoint tooling is at hand. Count the slides.
2. **Build the claim inventory.** For each slide, list every claim and every number with its slide number, in a table. Mark any claim that conflicts with another slide and send the conflict to the user before you design.
3. **Plan the slides.** Write one takeaway per slide in a short headline. Decide whether a slide keeps its exhibit, merges with its neighbour, or moves to the appendix. Never drop a slide without the user's approval. Use the density limits in `references/density-and-type.md`.
4. **Build the slides in Paper.** Load the Paper tools with ToolSearch in one select query. Call get_guide with topic paper-mcp-instructions before the first write. Create one artboard per slide with mcp__paper__create_artboard at 1920 x 1080 px, named by slide number. Place content with mcp__paper__write_html, one write per visual group. Apply the type scale and the margins from `references/density-and-type.md`.
5. **Screenshot review every slide.** Call mcp__paper__get_screenshot on each artboard. List every issue: clipping, overlap, low contrast, uneven rows, empty space, filler images, more than 60 words. Fix each one, screenshot again, and repeat until the list is empty. Do not export a slide that still has an open issue.
6. **Export.** Follow `references/export-checklist.md`. Export the PDF with mcp__paper__export_combined_pdf and the PPTX with mcp__paper__export. Add the speaker notes to the PPTX, then confirm the slide count and the notes on every slide.
7. **Check and fix.** Dump the new deck text into `new.txt` in the same format as `old.txt`, then run `python -I scripts/deck_check.py old.txt new.txt`. The checker validates the text side only, so the screenshot review in step 5 is the visual gate. For each FAIL, restore the lost claim or number in the slide or the notes, rebuild the affected slide, screenshot it, export again, and rerun. Repeat until the score is 90 or higher with no lost numbers.

## Install
```sh
git clone https://github.com/mrigankad/deck-rebuild ~/.claude/skills/deck-rebuild
```
Restart Claude Code, then ask for it by name or run `/deck-rebuild`.

## Check the output
Every run ends with a checker pass. You can also run it yourself, no dependencies:
```sh
python scripts/deck_check.py scripts/examples/new-deck.txt
```

## The rules (20)
| # | Rule |
|---|---|
| 1 | Keep every claim and every number |
| 2 | One idea per slide |
| 3 | Headlines state the takeaway |
| 4 | Density limits |
| 5 | Type scale that reads from the back of a room |
| 6 | Numbers in the source's own form |
| 7 | Charts keep the source data |
| 8 | Notes carry the talk track, not new facts |
| 9 | Consistent grid on every slide |
| 10 | No filler images |
| 11 | Conflicts go to the user, not into the slides |
| 12 | Export that opens and matches the plan |
| 13 | Agenda and closing slides only when the source has them |
| 14 | Detail that the argument does not need goes to the appendix |
| 15 | Slide order follows the argument |
| 16 | Headline numbers match the body |
| 17 | Speaker notes read aloud in about 90 seconds |
| 18 | One accent colour, no decorative icons |
| 19 | Charts state the unit and the period |
| 20 | Fonts render the same on the reader's machine |

Full rules with examples are in [SKILL.md](SKILL.md).

## Repo layout
| Path | What |
|---|---|
| `SKILL.md` | the skill Claude loads |
| `references/claim-inventory.md` | claim inventory |
| `references/density-and-type.md` | density and type |
| `references/export-checklist.md` | export checklist |
| `scripts/deck_check.py` | output checker |

## Part of a set
One of a family of Claude Code skills that ship with a checker and a designed README. See also [humanize](https://github.com/mrigankad/humanize).

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md).

## License
[MIT](LICENSE)
