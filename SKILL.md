---
name: deck-rebuild
description: |
  Restyle an existing .pptx deck in Paper, one 1920 x 1080 artboard per slide, keeping every claim and
  number, then export to PDF and PPTX with speaker notes. Fixes layout, type and density and gives each
  slide one idea. Use when the user says "rebuild this deck", "restyle the slides", "make this deck
  cleaner", "redo the PowerPoint", or "fix the density of these slides".
metadata:
  version: "1.0.0"
---

# Deck Rebuild

## Why this exists
Most decks grew by accretion. Each slide holds five bullets, two charts and a footnote, and the speaker reads them aloud. A rebuild keeps what the deck says and changes how it is shown: one idea per slide, a headline that states the takeaway, numbers in the form the source uses, and notes that carry the spoken detail. The risk in any rebuild is losing a figure or a claim while tidying. This skill treats that loss as the main failure and checks for it before export.

A rebuild is also a review of the argument. A slide that cannot keep its claim without a supporting table is a slide the presenter must be ready to defend, so the rebuild shows where the support lives and who will explain it.

## Working rules
- The source deck is the only source of facts. Do not add a claim, figure, quote, logo or customer name. Do not drop one without saying so.
- Keep every number in the form the source uses: "240k" stays "240k" and "41 to 17" stays "41 to 17" unless the source defines a conversion.
- Keep the brand. If the source uses a logo, colours or a template owned by another organisation, keep them and change only the layout.
- Build a claim inventory before you design anything. `references/claim-inventory.md` shows how.
- Speaker notes come from the source's own talk track or from the slide's facts. Notes may explain a claim, but they never add one.
- Name every output file with the deck's short name, a version and the date, for example `<deck>-v2-2027-01-12.pdf`. Never overwrite the source deck.
- Work from one slide at a time. Finish, screenshot and clear a slide before you start the next one.
- Keep the slide number in the claim inventory identical to the page number in the exported PDF. A mismatch sends the reviewer to the wrong page.
- Do not add a chart the source does not have. Turning a table into a chart creates a new exhibit, so ask the user first.
- Set colours and type once in the Paper tokens or the shared styles. Do not hard-code a different colour on one slide.
- Keep a running list of every change to a number, a headline or a slide order. The list goes into the return message, so the user can review the rebuild without opening every slide.

## How to work
1. **Dump the old deck.** Extract the text of every slide and its notes into `old.txt` using the format in `references/claim-inventory.md`. Use the stdlib snippet there when no PowerPoint tooling is at hand. Count the slides.
2. **Build the claim inventory.** For each slide, list every claim and every number with its slide number, in a table. Mark any claim that conflicts with another slide and send the conflict to the user before you design.
3. **Plan the slides.** Write one takeaway per slide in a short headline. Decide whether a slide keeps its exhibit, merges with its neighbour, or moves to the appendix. Never drop a slide without the user's approval. Use the density limits in `references/density-and-type.md`.
4. **Build the slides in Paper.** Load the Paper tools with ToolSearch in one select query. Call get_guide with topic paper-mcp-instructions before the first write. Create one artboard per slide with mcp__paper__create_artboard at 1920 x 1080 px, named by slide number. Place content with mcp__paper__write_html, one write per visual group. Apply the type scale and the margins from `references/density-and-type.md`.
5. **Screenshot review every slide.** Call mcp__paper__get_screenshot on each artboard. List every issue: clipping, overlap, low contrast, uneven rows, empty space, filler images, more than 60 words. Fix each one, screenshot again, and repeat until the list is empty. Do not export a slide that still has an open issue.
6. **Export.** Follow `references/export-checklist.md`. Export the PDF with mcp__paper__export_combined_pdf and the PPTX with mcp__paper__export. Add the speaker notes to the PPTX, then confirm the slide count and the notes on every slide.
7. **Check and fix.** Dump the new deck text into `new.txt` in the same format as `old.txt`, then run `python -I scripts/deck_check.py old.txt new.txt`. The checker validates the text side only, so the screenshot review in step 5 is the visual gate. For each FAIL, restore the lost claim or number in the slide or the notes, rebuild the affected slide, screenshot it, export again, and rerun. Repeat until the score is 90 or higher with no lost numbers.

## What to return
- The paths to the exported PDF and PPTX.
- The claim inventory as a table, with each conflict marked.
- The checker score, the lost numbers and claims that remain (ideally none), and the slides over the word limit.
- A list of decisions you need from the user: merged or dropped slides, conflicts, brand questions.
- Keep the reply under 25 lines.

A return message in the right shape looks like this:

```
PDF: <path>/rebuilt-deck.pdf (14 slides)
PPTX: <path>/rebuilt-deck.pptx (14 slides, notes on every slide)
Claim inventory: 31 claims, 14 numbers, 1 conflict open (slides 4 and 9)
Checker: 96/100, no lost numbers
Decisions needed: merge slides 6 and 7; confirm which incident count stands
```

List the changes you made to slide order or to the set of slides, one line each, after the example. A reviewer should be able to see every structural change without opening the file.

---

## 1. Keep every claim and every number
Watch for: a slide that became a headline with the supporting figure gone.
Problem: the rebuilt deck says less than the source, and nobody notices until the board asks.
Before (source): "Incidents fell from 41 to 17 in two quarters."
After (rebuilt): "Incidents: 41 to 17 in two quarters."
Both forms keep the claim. The second drops only the decoration, not the facts.

## 2. One idea per slide
Watch for: a slide with five bullets, two charts and a footnote.
Rule: one takeaway, one exhibit. Move supporting detail to the notes or the appendix. If a slide holds two ideas, split it, and check that the split keeps every figure.
Before: a slide titled "Q3 update" with four bullets on cost, a bar chart, a timeline and a risk list.
After: a slide titled "Cost per incident fell by a third" with one bar chart and one line of support, and a second slide for the timeline.

## 3. Headlines state the takeaway
Watch for: "Overview", "Agenda", "Background", "Next steps" as the only headline.
Rule: each headline is a sentence in sentence case of twelve words or fewer, and it says what the audience should take away. Keep the topic label as a small kicker above it if the deck uses kickers.
Before: "Monitoring spend"
After: "Monitoring spend rose to 1.2M and replaced three vendors"

## 4. Density limits
Watch for: a slide body over 60 words, or a table with rows crammed under 32 px.
Rule: 60 words per slide at most, including labels. Table rows are 32 to 40 px tall at 1920 x 1080. Stretch nothing to fill space. When a slide has room, enlarge the type or cut a row, and never add a decorative image.
Before: a 110-word slide with a 12-row table at 24 px row height.
After: a 45-word slide with a 6-row table at 36 px row height, and the other six rows in the appendix slide.

## 5. Type scale that reads from the back of a room
Watch for: body text at 14 pt on a 1920 px artboard, five font families, a monospace face for headings.
Rule: headline 56 to 64 px, body 28 px at minimum, footnotes 18 px at minimum. Use one sans-serif family for display and body text. Do not set headings in a monospace face. Keep contrast at 4.5 to 1 for text.

## 6. Numbers in the source's own form
Watch for: "$240,000" where the source says "240k", or "about a million" where the source says "1.2M".
Rule: copy each figure with its unit, currency and period. Convert a unit only when the source converts it. Put any calculation the audience may question in the notes, with the inputs.
Before: "Savings of roughly 0.24 million dollars"
After: "Savings: 240k per year" with the notes stating "240k is the sum of the three vendor contracts, from the source table on slide 3."

## 7. Charts keep the source data
Watch for: a chart re-drawn from memory, an axis that starts at a different value, a legend that hides a series.
Rule: use the exact values from the source. Label the axes and the units. If the chart type changes, check the data still reads the same way. Follow the dataviz skill's rules for colour and labels when a chart is rebuilt.

## 8. Notes carry the talk track, not new facts
Watch for: notes that add a claim the slide does not make, or notes that are empty.
Rule: each slide has two to four sentences of notes. Use the source's own speaker notes first. Where the source has none, write notes that explain the slide's claims using only the slide's facts.
Before: notes "Mention the competitor's price cut too." when the source never mentioned one.
After: notes "Incidents fell from 41 to 17. Most of the drop came after the on-call change on slide 2."

## 9. Consistent grid on every slide
Watch for: a title that moves between slides, a margin that changes from 96 px to 40 px.
Rule: use the same margins, title position and footer on every slide. Pick one grid and keep it for the full deck.

## 10. No filler images
Watch for: stock photos of handshakes or abstract shapes placed in blank space.
Rule: fill spare space with larger type, a real chart from the source, or a row that moved from the cut slide. If the source has a photo that carries information, keep it. Do not add one.

## 11. Conflicts go to the user, not into the slides
Watch for: slide 4 says 17 incidents and slide 9 says 19.
Rule: list the conflict in the claim inventory and ask the user which number stands. Keep both in the inventory until they answer. Do not silently pick one.

## 12. Export that opens and matches the plan
Watch for: a PPTX that opens with a blank slide at the end, a PDF with a different slide count, notes missing from the PPTX.
Rule: confirm that the PDF page count and the PPTX slide count both equal the planned count. Open the PPTX once and check that every slide has its notes.

---

## 13. Agenda and closing slides only when the source has them
Watch for: an agenda slide added to a deck that never had one, or a closing slide with contact details the source does not give.
Rule: keep the agenda only when the source has one. A closing slide restates the ask or the next step from the source's own claims. Do not add a thank-you slide with new details.
Before: a new "Thank you, questions?" slide with an email address that appears nowhere else.
After: a closing slide "Decision needed: approve the 300k budget request by March", built from the source's last two claims.

## 14. Detail that the argument does not need goes to the appendix
Watch for: a main flow of 30 slides, several of them full tables.
Rule: slides that carry detail but not the argument move to an appendix after the closing slide. Every number stays in the appendix. The claim inventory records where each one went.
Before: slide 14, a 20-row cost table in the middle of the main flow.
After: slide 14 becomes "Detailed vendor costs (appendix A1)" with the same table, and the main flow cites the total once.

## 15. Slide order follows the argument
Watch for: a rebuild that copies the source order even where the argument needs a different one, such as a risk slide before the proposal that it qualifies.
Rule: order slides by the question each one answers for the audience. Keep the source order when it already works, and say in the return message when you changed it.
Before: slides in the order risks, background, proposal, where the risks refer to a proposal the audience has not yet seen.
After: background, proposal, risks, with the risk slide's headline naming the proposal it qualifies.

## 16. Headline numbers match the body
Watch for: a headline that says "down 40 percent" while the body shows a 38 percent figure from the same source.
Rule: a number that appears in a headline must appear in the body or the notes with the same value and unit. If the source itself disagrees, put it in the claim inventory as a conflict.
Before: headline "Incidents down 40%", body "41 to 17" (a 59 percent fall).
After: headline "Incidents down 59%", body "41 to 17 in two quarters", or a headline that states "41 to 17" and drops the percentage.

## 17. Speaker notes read aloud in about 90 seconds
Watch for: notes that run to a full page, or notes that are three words long.
Rule: two to four sentences per slide, roughly 90 seconds of speech at a normal pace. Notes restate the slide's claims in spoken form and name the next slide.
Before: "See the chart."
After: "Incidents fell from 41 to 17 over two quarters. Most of the drop followed the on-call change, which the next slide covers."

## 18. One accent colour, no decorative icons
Watch for: five accent colours on one slide, or a row of generic icons next to every bullet.
Rule: use one accent colour for emphasis and keep the rest neutral. Icons appear only where they encode a status or a category the source already uses.
Before: three bullets, each with a different coloured icon that means nothing.
After: three bullets in plain text, with the one bullet that needs attention marked by the accent colour.

## 19. Charts state the unit and the period
Watch for: a chart titled "Incidents" with an axis that could be a count, a rate or a percentage.
Rule: each chart title names the measure, the unit and the period, in the same words the source uses. The axis labels repeat the unit.
Before: chart titled "Trend".
After: chart titled "Incidents per quarter, Q1 to Q4 2026 (count)" with the y-axis labelled "Incidents".

## 20. Fonts render the same on the reader's machine
Watch for: a PPTX that opens with a substituted font and reflows every headline.
Rule: use a family that ships with the common office suites, or embed the font in the PPTX. Check the export on a second machine or in a second viewer before you hand it over.
Before: a headline set in a display face the reader does not have, which falls back to a wider font and wraps onto the chart.
After: the same headline in a family that ships with the office suite, with a line break checked in the PPTX.

## When not to act
- If the source deck uses a template that belongs to another organisation, keep its logo and colours. Ask before you change the brand.
- If the deck holds confidential client data, do not copy it to a shared location. Return the files to the user and say where they are.
- If the claim inventory finds conflicts between slides, stop before design and ask.
- Do not remove a slide the source contains. Merge it or move it to an appendix, and tell the user.
- Do not change speaker notes that the presenter wrote, unless the user asks. Propose a change in the return message instead.
- If the export tool cannot produce a PPTX that opens cleanly, say so. Deliver the PDF and the slide images, and mark the PPTX as a partial export.
- If the source is a scanned or image-only PDF, stop. No text can be dumped or checked, so ask for a text-based source.
- Do not share the rebuilt deck with an audience or upload it to a shared drive. Hand the files to the user, who decides where they go.
- If the rebuild would run past about 25 main-flow slides, ask whether the user wants a shorter main flow with an appendix before you start.
