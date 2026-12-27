# 3. No view statement

Status: accepted, 27 December 2026

Replaces the first consequence of [ADR 2](0002-a-group-makes-the-landscape.md), which kept
`view` for four cases.

## Context

Since every drawing is made from what the file declares, `view` was left for a landscape
without a group, a context of another system, `hide`, and a placement or an arrow's sides
that hold in one drawing only. No example used any of them, and the two hand-placed
MangaHub fixtures compile to the same drawings, byte for byte, with their placements in
braces and their sides on the arrows. The statement still cost five grammar rules, a
token the parser had to retype (`SCOPE`), two reserved words, and its own error messages,
recovery and completion.

## Decision

The language has no `view` statement and no `hide`. Both words can be ids. A drawing is
changed only by what is declared: placement on a declaration or in the braces of the
group, system or container the drawing looks inside, and `from` and `to` on the arrow.
A line that starts a view as it used to be written is one error that says so, and its
block is skipped.

## Consequences

- Files and shared links that use `view` no longer compile until its lines are moved.
- A box cannot be left out of one drawing, and a file cannot choose which system its
  context is about other than by putting that system first.
- A landscape needs a group.
- An arrow has the same sides in every drawing that shows it between its own two boxes.
- A box in the context cannot be placed for that drawing only, since the context has no
  braces. Placement on the declaration still reaches it.

Not chosen: keeping `view` out of the docs but in the grammar, since it would still need
maintaining, as in [ADR 1](0001-no-coordinates.md).
