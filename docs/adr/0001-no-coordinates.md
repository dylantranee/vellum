# 1. No coordinates in the language

Status: accepted, 25 December 2026

## Context

Besides `right-of web` and the like, an element could be placed at a coordinate, as in
`x: 120 y: 400`, and a relation could be written with its axis, as in `x: right-of web`.
No example used either. The numbers were also misleading: the drawing is shifted so that
everything fits, so a box at `x: 700` is not drawn 700 px from the edge.

## Decision

Elements are placed only against other elements. The `x:` and `y:` prefixes are gone from
the grammar, the model and the layout. The parser reports one as an error that names the
words to use instead.

## Consequences

- A drawing stays in order when a box it is built around moves.
- Files and shared links that use `x:` or `y:` no longer compile until they are changed.
- A box cannot be shifted by a few px from where `below` or an alignment puts it.

Not chosen: keeping coordinates but leaving them out of the docs, since they would still
need maintaining.
