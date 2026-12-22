# Vellum language reference

This is the one full reference for the Vellum language. The grammar itself is
[`vellum/adapters/antlr/Vellum.g4`](../vellum/adapters/antlr/Vellum.g4), and
[`examples/mangahub.c4`](../examples/mangahub.c4) is a complete example.

A file is a sequence of statements. Newlines and indentation do not matter,
except that a theme's kind must be on the same line as `theme`, and an id
followed by `->` at the start of a line always starts a relationship: it is
never the target, placement target or value of the line before.
A byte-order mark at the start of the file is ignored.
Comments start with `//` and run to the end of the line (`#` is reserved for
colors). The parser ignores them; the lexer keeps them on a hidden channel so
the playground can highlight them.

## Lexical elements

| Token | Form | Example |
|---|---|---|
| identifier | letter or `_`, then letters, digits, `_` | `backend_db` |
| string | double-quoted; `\"` and `\\` are the only escapes | `"Go, Gin"` |
| number | digits with an optional fraction | `140`, `12.5` |
| color | `#` then 3 or 6 hex digits | `#2f62b8` |

## Statements

| Statement | Form |
|---|---|
| theme | `theme KIND attribute*` |
| person | `person ID "Name" (attribute \| placement)*` |
| container | `container ID "Name" (attribute \| placement)* { component* }` (the block is optional) |
| component | `component ID "Name" attribute*`, inside a container |
| system | `system ID "Name" attribute* { container* }` (the block is optional) |
| relationship | `SOURCE -> TARGET "Description" attribute*` |
| view | `view KIND SCOPE { line* }` (the block is optional) |

A name or description may not be empty (`""`).

Ids are unique across persons, systems, containers and components, and every id a
statement refers to must be declared somewhere in the file, before or after
that statement. A container written inside a `system { ... }` block belongs to
that system and is drawn inside its boundary. A component belongs to the
container whose block it is written in.

## Attributes

An attribute is `name=value`. Each declaration kind accepts only its own
attributes, each at most once. `desc` and `tech` take text in quotes; every
other value is written without quotes and must be one of the listed choices or
a valid color. Anything else is an error with a suggestion.

| Attribute | On | Value | Meaning |
|---|---|---|---|
| `desc` | person, container, component, system | text in quotes | Description, wrapped under the name |
| `tech` | container | text in quotes | Technology, shown as `[Container: tech]` |
| `tech` | component | text in quotes | Technology, shown as `[Component: tech]` |
| `tech` | relationship | text in quotes | Technology, shown as `[tech]` under the label |
| `shape` | container | `box` (default), `terminal`, `browser`, `database` | Container shape |
| `color` | person, container, component, system, theme | `#rgb` or `#rrggbb` | Stroke and text color |
| `from` | relationship | `top`, `bottom`, `left`, `right` | Side of the source the arrow leaves |
| `to` | relationship | `top`, `bottom`, `left`, `right` | Side of the target the arrow enters |

## Themes

`theme person color=#3b7a1e` colors every element of that kind. The kinds are
`person`, `system`, `container` and `component`. A theme sets at least one attribute, and
each kind is themed at most once. An inline `color=` on an element overrides
its theme. Without either, persons are green (`#3b7a1e`) and containers,
components and systems are blue (`#2f62b8`).

Every element has a white fill, with its stroke and text in its color.
Relationships are always dark grey (`#444444`) dashed lines with an open chevron, and labels are
dark grey (`#444444`) text on a white background.

## Views

A view draws the model at one level. Its kind and its scope are on the same line
as `view`, and `view`, `component` and `hide` are keywords, so none of them can be an id.

| Kind | Scope | Shows |
|---|---|---|
| `landscape` | none | every person, system and container with no system |
| `context` | a system | the system as one box, and what an arrow joins it to |
| `containers` | a system | its containers, and what an arrow joins them to |
| `components` | a container | its components, and what an arrow joins them to |

The same kind and scope is written once, and a file has at most 50 views.

| Line in a view | Meaning |
|---|---|
| `ID placement+` | Place the element in this view |
| `hide ID` | Leave the element out of this view |
| `A -> B from=SIDE to=SIDE` | Set the sides of the arrows from A to B in this view |

## Placement

Persons and containers are placed relative to each other. Systems are not
placed: a boundary is the bounding box of its containers plus 80 px of padding.
A system with no containers is an empty boundary just big enough for its label,
20 px around it, laid out after the unconstrained elements in their row.

| Form | Axis | Meaning |
|---|---|---|
| `right-of T gap=N` | x | left edge N px right of T's right edge |
| `left-of T gap=N` | x | right edge N px left of T's left edge |
| `below T gap=N` | y | top edge N px below T's bottom edge |
| `above T gap=N` | y | bottom edge N px above T's top edge |
| `align-left T`, `align-right T`, `align-center T` | x | line up that edge, or the center, with T |
| `align-top T`, `align-bottom T`, `align-middle T` | y | line up that edge, or the middle, with T |
| `x: N`, `y: N` | x or y | pin the coordinate to N |

Rules:

- `gap` defaults to 100 and may be at most 10000, as may `x:` and `y:`.
- `gap=0` between two elements an arrow joins leaves no room for the arrow: a
  warning, not an error.
- A single directional constraint also centers the element on the other axis.
  `right-of reader` puts the element beside `reader`, vertically centered on it.
- Use the `x:` and `y:` prefixes to set both axes separately:
  `x: right-of tui gap=190  y: below tui gap=80`. A prefix must match its
  relation (`x: below a` is an error).
- An element has at most one constraint per axis.
- Placement may not form a cycle (`a right-of b`, `b below a`).
- The target must be a person or a container, not a system.
- Elements with no constraint at all are laid out left to right.

Layout errors:

- two nodes that overlap
- a person or container that is not a member of a system but overlaps its boundary
- two systems whose boundaries overlap

A layout error is reported at the element whose placement caused it: of two
overlapping nodes the placed one (the later one when both are placed), a node
placed onto a boundary, or the member whose placement grew its boundary onto a
node or another system.

## Relationships

`source -> target "Description" tech="..." from=SIDE to=SIDE`

Both ends must be persons or containers, and an element cannot relate to
itself. The same arrow (source, target and description) is drawn once; two
arrows between the same elements need different descriptions. Routing is automatic:

- **Straight**, when the two boxes overlap horizontally or vertically. The
  arrow points at the target's centre when that centre lies in the overlap and
  no other arrow uses that side of the target.
- **L-shape** (one bend) otherwise, choosing the variant that does not cross
  another node.
- **Z-shape** (two bends) through the midline between the two boxes, when both
  L-shapes would cross a node. If every option crosses a node, Vellum keeps the
  first L and prints a warning.
- `from=` and `to=` force the sides. Perpendicular sides give an L, opposite
  sides a Z, and the same side a U that runs 20 px outside it. When that shape
  would run through either box, the arrow leaves its side, goes around the
  boxes 20 px clear of them and enters the target side from outside; if it
  still has to cross one of them, Vellum prints a warning.
- When several arrows use the same side of a box, their attachment points are
  spread evenly over its middle two thirds, symmetric about its centre (two
  arrows sit at 1/6 and 5/6, three at 1/6, 1/2 and 5/6), ordered by where the
  other end is.

The label is the description followed by `[tech]`. It is wrapped to at most
180 px, narrower on a short horizontal segment so the arrowhead stays visible.
It is placed on the longest segment, moved aside if it would cover a node or an
earlier label, and drawn on a white background. A label never sits across a
system boundary line: when an arrow crosses the boundary, the label goes on the
part of the segment on the source side, so arrows from persons keep their
labels outside the system.

## When errors are reported

The grammar accepts more than the language does. Syntax errors come from the
parser, one per broken statement: after an error the parser skips to the next
line that starts a statement (a keyword, `}` or an id not followed by `=`), so
every broken line is reported and the lines after it add no errors of their
own. A `#` comment at the start of a line or a `/* */` comment is one error,
at its first character, and the parser reads past it. A statement other than
a container inside a system is `only containers can go inside a system` when a
later `}` closes the system, and `missing '}' to close system 's'` when none
does. Every rule above that the grammar cannot express (unique and declared
ids, attribute names and values, quoting, escapes, empty names and
descriptions, themes, repeated arrows, placement targets and cycles,
relationship endpoints, the `gap`, `x:` and `y:` limit) is checked once the syntax is clean and reported at
the token it concerns, one error per token, so both unknown ends of an arrow
are reported, and a bad side with them. A declaration with an error still
declares its id: its own placements are skipped and references to it add no
errors.
Overlaps are found last, after layout. Errors are listed in source order. Every
error has a line and column, counted in characters, the source line with carets
under the problem and, for a near miss, a "did you mean" suggestion; a suggested
element names the line it is declared on: `did you mean 'catalog' (line 21)?`.
A missing token is reported just after the token before it, also when it is
missing at the end of a line.

A misspelt declaration is blamed instead of its references. When two or more
references use a name declared nowhere, a single declared id is its near miss,
and that id has fewer references of its own, the one error is at the
declaration, `3 references use 'catalog', not 'catalo'` with the hint
`rename it 'catalog'`, and each reference gets a note,
`declared as 'catalo' on line 21`. Otherwise (one reference, or a well-used
declaration) each reference keeps its error and the near miss's declaration
gets a note, `used as 'redaer' on line 3`. An unknown element with no near miss
has the hint `declare it with person, container or system`. When two declared ids are
equally near, or one id is the near miss of two names, there are no notes.
Notes are not errors: they are not counted, and the CLI prints them after the
errors as `file:line:col: note: message`.

Messages use the language's own words (element, kind, side, arrow), never the
parser's token names, and follow one pattern: what is wrong, then what was
expected, as in `unknown side 'lft'; expected top, bottom, left or right`.
Some examples:

| Source | Message |
|---|---|
| `person admin` | `expected a name in quotes, e.g. "Admin"` |
| `theme` alone on a line | `expected person, container or system after 'theme'` |
| `a -> b` | `expected a description in quotes` |
| `a ->` with `b -> c "x"` on the next line | `expected an element id after '->'` |
| `person b "B" right-of` | `expected an element id after 'right-of'` |
| `a -> "b" "x"` | `expected an element id after '->'`, hint `write b without quotes` |
| `a -> container "x"` | `'container' is a keyword` |
| `person a "A" =` | `expected an attribute name before '='` |
| `person b "B" gap=20` | `'gap' must follow right-of, left-of, above or below` |
| `reader "Reader"` | `expected person, container or system before 'reader'` |
| `system s "S" { } desc="x"` | `attributes of system 's' go before '{'` |
| `person a 'A'` | `names use double quotes` |
| `a > b "x"` | `unexpected character '>'`, did you mean `->` |
| `person a “A”` | `unexpected character '“'`, did you mean `"` |
| `x: -60` | `numbers can't be negative` |
| a NUL character | `unexpected character U+0000` |
| `gap 20` | `missing '=' after 'gap'` |
| `desc= right-of b` | `expected a value after 'desc='` |
| `system s "S" {` with no `}` | `missing '}' to close system 's'` |
| `person p "P"` inside a system closed later | `only containers can go inside a system` |
| `person 1a "A"` | `an id must start with a letter or '_'` |
| `rigt-of b` | `unknown keyword 'rigt-of'`, did you mean `right-of` |
| `# note` | `unexpected character '#'`, did you mean `//` |
| `/* note */` | `unexpected '/*'; comments start with '//'` |
| `person a "A"` twice | `'a' is already declared on line 1` |
| `desc="x" desc="y"` | `'desc' is already set` |
| `person a "A" below a` | `'a' cannot be placed against itself` |
| `below a above a` | `'b' is already placed on the y axis`, at `above` |
| `a -> s` for a system `s` | `relate to a container of 's', not the system` |
| `person a "A" below s` for a system `s` with no containers | `'s' has no containers to place against` |
| `person a "A" tech="x"` | `a person has no 'tech'; expected desc or color` |
| `theme persn` | `unknown kind 'persn'; expected person, system, container or component` |
| `x: below a` | `'below' places on the y axis; use 'y:'` |
| `theme person` | `expected an attribute after 'theme person'` |
| `theme person color=#222` after `theme person color=#111` | `person is already themed on line 1` |
| `a -> b "x"` twice | `a -> b "x" is already drawn on line 3` |
| `person a ""` | `the name is empty` |
| `a -> b ""` | `the description is empty` |
| `"A\q"` | `unknown escape '\q'; use \" or \\` |
| `desc=hello` | `desc takes text in quotes`, hint `write "hello"` |
| `color="#fff"` | `color takes a value without quotes`, hint `write #fff` |
| `x: 20000` | `x must be at most 10000` |

A misspelt keyword is suggested only where that keyword can stand: a statement
keyword at the start of a statement, a placement keyword after a person or a
container.

Warnings do not stop the drawing. `no room for the arrow a -> b` is reported
at a `gap=0` between two elements an arrow joins. Every other warning names the
arrow it concerns and is reported at that relationship: `arrow a -> c crosses 'b'`
when every route has to cross an element, and, when no clear place for the
label is left, `label of a -> c overlaps 'b'`, or `no clear spot for the label
of a -> c` when it meets only other labels or a boundary line.
