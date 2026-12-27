# 4. No alignment

Status: accepted, 27 December 2026

## Context

A box was placed against another with a direction (`right-of`, `left-of`, `above`,
`below`) or one of six alignment words (`align-top`, `align-center` and so on). A
direction already centres the box on the other axis, so alignment was needed only to
line a box up with a different box than the one it stands beside. No example used it.
The three MangaHub fixtures used it on five lines, and each could be written with
directions: two of the three drawings that used it are unchanged to within 1 px, and in
the third one box stands 57 px further from the rest.

The six words were more than half of the placement vocabulary, with their own grammar
rule, value type, completion and cheat sheet line.

## Decision

The language has no alignment words. A box is placed with directions only, one for each
axis at most. To line a box up with one it does not stand beside, place it against that
box, as in `api_client below library_model`. A line that uses an `align-` word is one
error that names the four directions.

The layout solver keeps its two centring constraints, since a direction uses them for the
other axis.

## Consequences

- Files and shared links that use an `align-` word no longer compile until the line is
  rewritten.
- A box cannot share an edge (top, bottom, left or right) with another. It shares the
  middle or the centre of the box it is placed against.
- A box cannot be in the column of one box and the row of another by name. Placing it
  against one of them gives the column or the row exactly, and the other follows from a
  gap, which can drift when a neighbouring box changes size.
- A box cannot be placed on one axis only. `above` and `below` also centre it, and
  `left-of` and `right-of` also level it.

Not chosen: reading directions as steps on a grid of shared columns and rows, which would
line boxes up without alignment words and without written gaps. It changes what `gap`
means and moves every existing drawing.
