# Claim inventory and the text dump

The inventory is the list that proves nothing was lost. Build it from the old deck before any design work, and rebuild it from the new deck afterwards. `scripts/deck_check.py` compares the two dumps. The inventory tells you why a FAIL happened.

## Dump format

The checker reads two plain text files in this format:

```
[slide 1]
Quarterly reliability review
Prepared for the operations board
notes: Open with the outage count, then move to the trend.
[slide 2]
Incidents fell from 41 to 17 in the last two quarters.
Mean time to repair dropped 38 percent after the on-call change.
notes: The on-call change is on the next slide.
```

Rules for the dump:

- Start each slide with `[slide N]` on its own line. Number slides from 1 in presentation order.
- One line per paragraph of body text. Shapes, tables and charts contribute their visible text only.
- One `notes:` line per slide, placed after the body lines. Leave the text empty when the slide has no notes.
- Keep numbers exactly as they appear. Do not reformat them in the dump.

## Extracting the old deck

Use the stdlib snippet below when no PowerPoint tool is available. Run it with `-I` and keep it outside the deck's folder, so no file next to the deck can shadow a module.

```python
import re
import sys
import zipfile
from xml.etree import ElementTree as ET

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"


def paragraphs(xml_bytes):
    root = ET.fromstring(xml_bytes)
    out = []
    for p in root.iter(A + "p"):
        s = "".join(t.text or "" for t in p.iter(A + "t")).strip()
        if s:
            out.append(s)
    return out


def slide_order(names):
    def key(n):
        return int(re.search(r"(\d+)\.xml$", n).group(1))
    return sorted((n for n in names if re.match(r"ppt/slides/slide\d+\.xml$", n)), key=key)


def dump(path):
    z = zipfile.ZipFile(path)
    names = z.namelist()
    lines = []
    for i, name in enumerate(slide_order(names), 1):
        lines.append(f"[slide {i}]")
        lines.extend(paragraphs(z.read(name)))
        notes_name = f"ppt/notesSlides/notesSlide{i}.xml"
        notes = " ".join(paragraphs(z.read(notes_name))) if notes_name in names else ""
        lines.append(f"notes: {notes}")
    print("\n".join(lines))


if __name__ == "__main__":
    dump(sys.argv[1])
```

Run it like this, and write the output to a file in your scratch folder:

```bash
python -I extract_dump.py path/to/old-deck.pptx > old.txt
```

Caveats to check by eye:

- The snippet orders slides by file name. Confirm the order against the deck. The order in `ppt/presentation.xml` is the true one when a deck has been reordered.
- Notes pages may hold a slide-number placeholder. Remove that line from the dump if it appears.
- Grouped shapes and tables are read in document order. Check any slide with a table against the slide itself.

Run the same snippet on the rebuilt PPTX to produce `new.txt`.

## Building the inventory

Make one table per deck. Columns: slide, type, text as written, status.

| Slide | Type | As written in the source | Status in rebuild |
|---|---|---|---|
| 2 | number | 41 to 17 | kept, slide 2 headline |
| 2 | claim | Mean time to repair dropped 38 percent after the on-call change. | kept in body, shortened to "MTTR down 38 percent" |
| 3 | number | 240k per year | kept, slide 3 callout |
| 3 | claim | Three vendors were replaced with one platform. | moved to notes, flagged for review |
| 4 | conflict | Slide 4 says 17 incidents, slide 9 says 19. | open: user to confirm |

Types are `number`, `claim`, `date`, `name`, `quote`, `conflict`. Mark every row. A row never disappears from the table. Its status changes.

## What counts as a claim

- A sentence with a verb that states a fact, a result, a plan or a commitment.
- A label that states a figure, such as "Budget request: 300k".
- A date that carries a commitment, such as "pilot by March".

What does not count: a section label on its own, a decorative caption, a slide number, a logo credit line that the user has asked to remove.

## Reading the checker output

- Lost numbers are the strictest signal. Each one is a figure present in the old dump and absent from the new one. Restore it, or record in the inventory why it was removed and get the user's approval.
- Lost claims use word coverage. A claim counts as kept when at least half of its content words appear somewhere in the new text. A reworded claim can still fail. Read the flagged sentence and check the meaning by hand.
- Dense slides are slides whose body text exceeds the word limit. Cut words from the slide body, not from the notes.
- Missing notes are slides whose `notes:` line is empty in the new dump.
