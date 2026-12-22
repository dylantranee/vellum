# Vellum language reference

This is the one full reference for the Vellum language. The grammar itself is
[`vellum/adapters/antlr/Vellum.g4`](../vellum/adapters/antlr/Vellum.g4), and
[`examples/mangahub.c4`](../examples/mangahub.c4) is a complete example.

A file is a sequence of statements. Newlines and indentation do not matter,
except that a theme's kind must be on the same line as `theme`, a view's kind
and scope on the same line as `view`, and an id followed by `->` at the start of a line always starts a relationship: it is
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
| group | `group "Name" { (person \| system)* }` |
| relationship | `SOURCE -> TARGET "Description" attribute*` |
| view | `view KIND SCOPE { line* }` (the block is optional) |

A name or description may not be empty (`""`).

Ids are unique across persons, systems, containers and components, and every id a
statement refers to must be declared somewhere in the file, before or after
that statement. A container written inside a `system { ... }` block belongs to
that system and is drawn inside its boundary. A component belongs to the
container whose block it is written in, and is drawn only in a view of that
container. `person`, `container`, `component`, `system`, `group`, `theme`, `view` and
`hide` are keywords, so none of them can be an id.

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

## Groups

A group says which people and systems belong together, such as those of one
company:

```
group "Shoe company" {
  person agent "Support agent"
  system shop "Online shop" { container web "Storefront" }
}
```

A `landscape` view draws it as a dotted box around its members, 80 px from them,
with its name at the bottom left. No other drawing shows it, and Vellum prints a
warning when the file has no `landscape` view. A person or system is in at most
one group, and a group cannot hold another. Its name is not an id: nothing refers
to it, and it takes no attributes. A box that is not in a group cannot overlap it.

## Themes

`theme person color=#3b7a1e` colors every element of that kind. The kinds are
`person`, `system`, `container` and `component`. A theme sets at least one attribute, and
each kind is themed at most once. An inline `color=` on an element overrides
its theme. Without either, persons are green (`#3b7a1e`) and containers,
components and systems are blue (`#2f62b8`). A system that is external in a view
takes its color from [the list under Views](#views) instead, not from
`theme system`.

Every element has a white fill, with its stroke and text in its color.
Relationships are always dark grey (`#444444`) dashed lines with an open chevron, and labels are
dark grey (`#444444`) text on a white background.

## Views

A file declares its elements and arrows once, and each view draws them at one
level. A file with no view is one drawing of its people and containers, with
each system as a boundary. A file with views is one drawing per view.

```
person reader "Reader"
system mangahub "MangaHub" {
  container tui "TUI client" shape=browser
  container backend "Backend" tech="Go, Gin" {
    component library "library" tech="Gin, SQLite"
  }
}
system anilist "AniList API"

reader   -> tui     "Uses the terminal UI"
tui      -> library "Updates progress using" tech="HTTP"
mangahub -> anilist "Builds its seed catalog from"

view context mangahub
view containers mangahub {
  tui right-of reader gap=230
  backend right-of tui gap=190
  tui -> backend from=right to=left
}
view components backend { library right-of tui gap=300 }
```

| Kind | Scope | Shows |
|---|---|---|
| `landscape` | none | every person, system and container with no system |
| `context` | a system | the system as one box, and what an arrow joins it to |
| `containers` | a system | its containers, and what an arrow joins them to |
| `components` | a container | its components, and what an arrow joins them to |

The block is optional, and a view may stand before the elements it shows. The
same kind and scope is written once, and a file has at most 50 views. A file draws
at most 5000 arrows, counted over all its views.

The scope of a `containers` or `components` view is a boundary, and a container
in a system has its boundary inside the system's. Every other system is one box.
What is inside a box is represented by that box, and an arrow is lifted to the
boxes that represent its ends. Above, `tui -> library` is drawn from TUI client to
Backend in the containers view, and `reader -> tui` from Reader to MangaHub in the
context view.

- An arrow is left out when both ends are the same box or one end is a boundary
  in this view.
- An arrow written between exactly the two boxes replaces every lifted arrow
  between them, in both directions.
- Lifted arrows between the same boxes with the same description and technology
  are drawn once.

Any system drawn as a box is external, with the type line
`[Software System, External]`, except the scope of a `context` view and every
system in a `landscape`. Each system that is external in some view has its own
color, the same in all of them, in the order they are declared: orange `#b35900`,
red `#b8152f`, purple `#7a3e9d`, teal `#0b7285`, magenta `#b0247a`, brown
`#7a5230`, then orange again. An inline `color=` wins and does not shift the
colors of the others.

| Line in a view | Meaning |
|---|---|
| `ID placement+` | Place the element in this view |
| `hide ID` | Leave the element out of this view |
| `A -> B from=SIDE to=SIDE` | Set the sides of the arrows from A to B in this view; one side is enough |

A line may name only what the view shows. Hiding an element also leaves out its
arrows, but never another element. The scope cannot be hidden.

## Placement

Elements are placed relative to each other. In a file with no view, placement
goes on the declaration of a person or a container. In a file with views, it goes
inside each view, on a line that starts with the element's id, and any box the
view shows can be placed.

A boundary is not placed: it is the bounding box of its members plus 80 px of
padding, and a boundary inside another adds its own 80 px. A system or container
with nothing inside is an empty boundary just big enough for its label, 20 px
around it, laid out after the unconstrained elements in their row.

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
- The target must be a box, not a boundary.

Elements with no constraint at all go here:

- In a file with no view, or in a `containers` or `components` view, when nothing
  is placed: people in a column on the left, 80 px apart, and everything else left
  to right in one row, lined up by the middle with the first person. Boxes are
  80 px apart, 80 px more for each boundary line between them, and further where
  the label between two of them needs it.
- In a file with no view where something is placed, left to right in one row.
- In a `context` view, in three columns 230 px apart: people on the left, the
  scope in the middle, everything else on the right. Each column is stacked 80 px
  apart and centred on the same line. When the left and the right hold as many
  boxes and none is placed, the boxes stand level in pairs. Once some are placed,
  the unplaced ones on one side go level with the boxes across that have none
  beside them, when there are as many. An unplaced box keeps its column when others
  are placed. If its spot is taken, it moves down in that column until it is clear,
  with the unplaced boxes after it below it. A box placed only by its height
  (`y: 400`, `align-top`, `align-middle` or `align-bottom`) also keeps its column.
- In any other view, left to right in one row that keeps the members of a
  boundary together. Once a box is placed, an unplaced one that nothing is placed
  against goes below everything placed, inside its own boundary.

Layout errors:

- two nodes that overlap
- a node that is not inside a boundary or group but overlaps it
- two boundaries or groups that overlap, neither inside the other

A layout error is reported at the element whose placement caused it: of two
overlapping nodes the placed one (the later one when both are placed), a node
placed onto a boundary, or the member whose placement grew its boundary onto a
node or another boundary. In a view, that is the first line that places the
element, or the view's scope when no line does.

The middle of a person, for `align-middle`, `right-of` and `left-of`, is the
middle of the body, without the head.

A description wraps at 200 px. No word of it, or of an arrow's label, stands alone
on a line when another line break, or a box up to 40 px wider, prevents it. People in one drawing
grow for this together.

## Relationships

`source -> target "Description" tech="..." from=SIDE to=SIDE`

In a file with no view, both ends must be persons, containers or components. In a
file with views they may be systems too, and `from=` and `to=` go on a line inside
a view instead of here. An element cannot relate to itself or to one that
contains it. The same arrow (source, target and description) is drawn once; two
arrows between the same elements need different descriptions. Routing is automatic:

- **Straight**, when the two boxes overlap horizontally or vertically. The
  arrow points at the target's centre when that centre lies in the overlap and
  no other arrow uses that side of the target.
- **L-shape** (one bend) otherwise, choosing the variant that does not cross
  another node.
- **Z-shape** (two bends) through the midline between the two boxes, when both
  L-shapes would cross a node. If every option crosses a node, Vellum keeps the
  first L and prints a warning.
- In a `context` view, an arrow between neighbouring columns leaves the outer
  box at the middle of its side and bends 32 px from the scope, or runs straight
  when it is level with the scope. Where several would share that bend, the next
  ones bend 14 px further out. The label sits between the outer box and the bends.
- Bends are rounded. An arrow meets a person at the body, the head or the
  shoulder, never in the empty space beside the head.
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
boundary line: when an arrow crosses the boundary, the label goes on the
part of the segment on the source side. The label of an arrow from a person that
crosses a boundary stays outside it, on the longest part of the arrow there. When
the gap there is too small for it, Vellum makes the gap just large enough and
moves everything beyond it along, so `gap=150` can be drawn as `gap=180`. It says
so in a warning if one of the two boxes is placed. An arrow may run through a boundary's own name; Vellum
does not route around it.

## When errors are reported

The grammar accepts more than the language does. Syntax errors come from the
parser, one per broken statement: after an error the parser skips to the next
line that starts a statement (a keyword, `}` or an id not followed by `=`), so
every broken line is reported and the lines after it add no errors of their
own. A `#` comment at the start of a line or a `/* */` comment is one error,
at its first character, and the parser reads past it. A statement that cannot
stand in a block is `only containers can go inside a system`, `only components
can go inside a container` or `only placement, hide and arrows can go inside a
view` when a later `}` closes the block, and `missing '}' to close system 's'`
(or `container 'c'`, or `'view context s'`) when none does. Every rule above that the grammar cannot express (unique and declared
ids, attribute names and values, quoting, escapes, empty names and
descriptions, themes, repeated arrows, placement targets and cycles,
relationship endpoints, view kinds and scopes, the `gap`, `x:` and `y:` limit) is checked once the syntax is clean and reported at
the token it concerns, one error per token, so both unknown ends of an arrow
are reported, and a bad side with them. A declaration with an error still
declares its id: its own placements are skipped and references to it add no
errors. In a file with views, placement or sides outside a view are one error, at
the first, and each other one gets a note.
Whether a view shows what its lines name is checked once all of that is clean, and
overlaps are found last, after layout. Errors are listed in source order. Every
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
has the hint `declare it with person, system, container or component`. When two declared ids are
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
| `theme` alone on a line | `expected person, system, container or component after 'theme'` |
| `a -> b` | `expected a description in quotes` |
| `a ->` with `b -> c "x"` on the next line | `expected an element id after '->'` |
| `person b "B" right-of` | `expected an element id after 'right-of'` |
| `a -> "b" "x"` | `expected an element id after '->'`, hint `write b without quotes` |
| `a -> container "x"` | `'container' is a keyword` |
| `person a "A" =` | `expected an attribute name before '='` |
| `person b "B" gap=20` | `'gap' must follow right-of, left-of, above or below` |
| `reader "Reader"` | `expected person, system or container before 'reader'` |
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
| `component x "X"` outside a container | `a component goes inside a container` |
| `component x "X" below y` | `a component is placed in a view` |
| `component x "X" shape=box` | `a component has no 'shape'; expected desc, tech or color` |
| `s -> c "x"` for a container `c` of system `s` | `'s' contains 'c'; no arrow can join them` |
| `person a "A" below b` in a file with views | `'a' is placed outside a view`, hint `move it into a view` |
| `a -> b "x" from=left` in a file with views | `the sides of a -> b are set outside a view`, hint `move them into a view` |

In these, `s` is a system with a container `c`, and `p` is a person:

| Source | Message |
|---|---|
| `group "A" { c }` with a container, a group or an arrow in it | `only people and systems can go inside a group` |
| `group "A"` twice | `group "A" is already declared on line 4` |
| `view` alone on a line | `expected landscape, context, containers or components after 'view'` |
| `view container s` | `unknown view 'container'; expected landscape, context, containers or components`, did you mean `containers` |
| `view context` | `expected a system after 'view context'` |
| `view context c` | `'c' is a container; a context view takes a system` |
| `view landscape s` | `a landscape view takes no scope` |
| `view context s` twice | `view context s is already declared on line 12` |
| `c right-of p` in `view context s` | `'c' is not in this view` |
| `p right-of s` in `view containers s` | `place against a container of 's', not the system` |
| `p` alone in a view | `expected a placement or '->' after 'p'` |
| `p -> c "x"` in a view | `an arrow in a view takes no description`, hint `write the arrow outside the view` |
| `p -> c` in a view | `expected from= or to= for p -> c` |
| `p -> c from=left` in a view with no such arrow | `no arrow p -> c in this view` |
| `hide s` in `view context s` | `'s' is what the view shows; it cannot be hidden` |
| `hide p` outside a view | `hide goes inside a view` |

A misspelt keyword is suggested only where that keyword can stand: a statement
keyword at the start of a statement, a placement keyword after a person or a
container, or after an element's id in a view.

Warnings do not stop the drawing. `gap=150 is too small for
the label of a -> b; drawn as gap=180` is reported at the line that places the box. `no room for the arrow a -> b` is reported
at a `gap=0` between two elements an arrow joins, `the components of 'c' are not
drawn; add view components c` at a container whose components have no view, and
`'s' has no containers` or `'c' has no components` at the scope of a view with
nothing inside. A group with no members, or in a file with no `landscape` view, gets a
warning too. Every other warning names the arrow it concerns and is reported
at that relationship, or at the view's line that sets its sides, and ends with
the view when the file has several, as in `in view containers s`: `arrow a -> c crosses 'b'`
when every route has to cross an element, and, when no clear place for the
label is left, `label of a -> c overlaps 'b'`, or `no clear spot for the label
of a -> c` when it meets only other labels or a boundary line.
