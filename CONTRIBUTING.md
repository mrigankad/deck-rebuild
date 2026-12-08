# Contributing to deck-rebuild

Each rule should describe a real slide that failed, with the fix that worked. Keep examples generic.

## Adding a rule

1. Open an issue with three real examples of the problem. Replace client names, figures and logos with placeholders before you share them.
2. Add a rule section to `SKILL.md`, numbered after the last one. Include a Watch for line, a Problem line, and a Before and After pair written fresh.
3. If a count or a text pattern can catch the problem, add a check to `scripts/deck_check.py` with a cost and a clear FAIL message.
4. Run `python -I scripts/deck_check.py scripts/examples/old-deck.txt scripts/examples/new-deck.txt` and confirm the score stays between 40 and 80.
5. Run the checker on a clean rebuild dump you wrote for the test. Confirm the new check does not fire on good text.

## Style

This skill follows its own rules: every claim and number kept, one idea per slide, headlines that state the takeaway, no monospace headings, no filler images, no em or en dashes, and no emoji.
