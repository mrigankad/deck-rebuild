# Export checklist

Work through this list in order. Each step depends on the one before it.

## Before export

- [ ] Every artboard is 1920 x 1080 px and named with its slide number.
- [ ] The claim inventory has no open conflict. Conflicts are either resolved or listed for the user.
- [ ] Every slide has passed the screenshot review: no clipping, overlap, low contrast, uneven rows, empty space or filler images.
- [ ] Every slide body is at or under its word budget (see `density-and-type.md`).
- [ ] Every table row sits between 32 and 40 px tall, with the same height in each table.
- [ ] Every figure has a source line where the source gives one.
- [ ] Speaker notes are written for every slide, two to four sentences each, using only facts from the slide or the source notes.

## Paper steps

1. Call mcp__paper__finish_working_on_nodes after the last edit to each board.
2. Call mcp__paper__get_screenshot on each slide once more, as the final visual check.
3. Export the combined PDF with mcp__paper__export_combined_pdf. Keep the file in the output folder the user named.
4. Export the PPTX with mcp__paper__export. If the tool offers only image or PDF output for a board, say so in the return message and build the PPTX from the approved slide images, one per slide, at 1920 x 1080.

## PPTX steps

1. Open the PPTX and confirm the slide count equals the planned count.
2. Confirm every slide has its speaker notes. Add missing notes in the notes pane, not on the slide.
3. Confirm no slide holds placeholder text such as "Lorem", "Click to add" or "TBD".
4. Save the file under a new name. Do not overwrite the user's original deck.

## Page-count check

| Output | Expected count |
|---|---|
| PDF pages | equal to the planned slide count |
| PPTX slides | equal to the planned slide count |
| Notes lines in the new dump | equal to the planned slide count |

## After export

- [ ] Extract the rebuilt PPTX into `new.txt` with the snippet in `claim-inventory.md`.
- [ ] Run `python -I scripts/deck_check.py old.txt new.txt`.
- [ ] Fix every FAIL in the slide or the notes, then rebuild, re-screenshot and re-export the affected slides.
- [ ] Rerun the checker until the score is 90 or higher and no number is lost.
- [ ] Return the paths and the score to the user.

## Files to name in the return message

- The PDF path.
- The PPTX path.
- The claim inventory table.
- The checker score and the remaining FAIL lines, if any.
