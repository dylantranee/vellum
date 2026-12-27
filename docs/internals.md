# How Vellum draws and reports

The rules behind the [language reference](language.md), for people who work on
Vellum.

## Colors

Without a theme or an inline `color=`, persons are green (`#3b7a1e`) and
containers, components and systems are blue (`#2f62b8`). Every element has a
white fill, with its stroke and text in its color. Relationships are dark grey
(`#444444`) dashed lines with an open chevron, and labels are dark grey text on a
white background.

A system drawn as a box is external, except the scope of a `context` view, every
system in a `landscape`, and the first system of a file that has a single drawing and
no view. External means outside the scope, not owned by someone else,
so a system in the scope's group is external too. The drawing does not say so, but
each system external in some view has its own color, the same in all of them, in the order they are declared: orange `#b35900`, red
`#b8152f`, purple `#7a3e9d`, teal `#0b7285`, magenta `#b0247a`, brown `#7a5230`,
then orange again. An inline `color=` wins and does not shift the others; `theme
system` does not apply to them.

In a landscape with groups, the people of a group have one color and its systems another,
teal and blue, magenta and purple, orange and red, then teal and blue again. Each system
outside every group has its own: the one it has in the other views when no group uses it,
or else the first left of orange, purple, brown, red, magenta and grey. Once those run out
they repeat. People outside stay green. An inline `color=` or a theme wins, and does not
shift the others.

The names that `color=` takes are these nine: the defaults, dark grey and the six above.
A name is replaced by its hex value when the file is read, and `gray` is read as `grey`.

## Boundaries

A boundary is not placed: it is the bounding box of its members plus 80 px of
padding, and a boundary inside another adds its own 80 px. A person in a group counts as at
least 204 px wide, the width of the narrowest box, so a box of that width placed above or below them does not move the
outline. A `components` view draws the system's
only when another container of that system is shown. A boundary with nothing inside, as in `view containers s` for a system with no containers, is an empty boundary just big enough for its label, 20 px
around it, laid out after the unconstrained elements in their row.

## Views nobody wrote

Every file gets the views it calls for: a `landscape` when a group has members, a context, a
`containers` view for each system with containers, and a `components` view for each container with components. A written view
replaces the made one with its kind and scope, and any written context replaces the made
context. Their keys are the same, so the open tab stays open when the author writes the
view out. Written ones come first in the 50 a file may have.

Drawings go from landscape to components, and within a kind in the order their scopes are
declared, so writing a view never moves a tab.

- The context is about the first system that has containers. Unlike a written one, it
  shows every person and system and the containers outside a system, joined to its scope
  or not, so nothing typed goes missing. When there is a landscape, which shows all of them,
  the context shows only what its scope is joined to. With no system it is a landscape.
- When no group has members, no system has containers, no container has components and no view is written, there
  is one drawing, with the key `diagram` and no tabs. It is laid out like a context of the first system.

Placement on a declaration, and `from` and `to` on an arrow, hold in every view that draws
both ends. A placement line in the braces of a system or a container is for its
`containers` or `components` drawing, and one in a group for the landscape, written or not. For each element, the first of these
with a placement gives both axes: the view, the braces of its scope or of a group, the declaration. A
placement from the braces or a declaration that would close a cycle with a nearer one is
left out.

## Boxes with no placement

- In a `containers` or `components` view, when nothing
  is placed: people in a column on the left, 80 px apart, and the boxes inside the
  system left to right in one row, lined up by the middle with the first person. Boxes are
  180 px apart, 80 px more for each boundary line between them, and further where
  the label between two of them needs it.
- In those two views, the systems outside the outline stand in a column 180 px to the
  right of it, at least 100 px apart, as below a box, each with its middle level with the box it is
  connected to, or halfway between the highest and the lowest of several. Those that
  would come closer move apart around the middle one, or the first of the two in the middle,
  which stays level. Of those that would be equally high, the one whose
  arrow is written first goes on top. One that a box inside the outline or a person is
  placed against stays in the row.
- In a `landscape` view when nothing is placed, left to right in one row, lined up
  by the middle, with the same space between boxes.
- In a `context` view, in three columns 230 px apart: people on the left, the
  scope in the middle, everything else on the right. Each column is stacked 80 px
  apart and centred on the same line. When the left and the right hold as many
  boxes and none is placed, the boxes stand level in pairs. Once some are placed,
  the unplaced ones on one side go level with the boxes across that have none
  beside them, when there are as many. People, or the boxes on the right, that
  are placed only against each other stay centred on the scope together. An
  unplaced box keeps its column when others are placed. If its spot is taken, it
  moves down in that column until it is clear, with the unplaced boxes after it
  below it. A box placed only by its height
  (`align-top`, `align-middle` or `align-bottom`) also keeps its column.
- In a `containers`, `components` or `landscape` view, the unplaced boxes keep that
  column and row when others are placed. If the spot of one is taken, a person moves
  down and any other box moves right, together with what is placed against it. The
  row keeps the members of a boundary together, and the container a `components` view
  looks inside stands where it is declared among the others, or after them if the
  boxes do not fit that way.
- A box with nothing placed against it goes below everything placed, inside its own
  boundary, when staying in the row would stretch that boundary over a box outside
  it. All of them do when the drawing would otherwise have a layout error.

Layout errors:

- two nodes that overlap
- a node that is not inside a boundary or group but overlaps it
- two boundaries or groups that overlap, neither inside the other

When a written gap is what keeps a box on a boundary, the hint is `use a larger gap, or
leave gap= out`.

A layout error is reported at the element whose placement caused it: of two
overlapping nodes the placed one (the later one when both are placed), a node
placed onto a boundary, or the member whose placement grew its boundary onto a
node or another boundary. In a view, that is the first line that places the
element, or the view's scope when no line does.

The middle of a person, for `align-middle`, `right-of` and `left-of`, is the
middle of the body, without the head.

A box is at least 204 by 136 px, next to a person of 180, and grows with its text.
A description wraps at 200 px. No word of it, or of an arrow's label, stands alone
on a line when another line break, or a box up to 40 px wider, prevents it. People in one drawing
grow for this together.

## Arrows in a view

- An arrow is left out when both ends are the same box or one end is a boundary
  in this view.
- An arrow written between exactly the two boxes replaces every lifted arrow
  between them, in both directions.
- Lifted arrows between the same boxes with the same description and technology
  are drawn once.

## Arrow routes

- **Straight**, when the two boxes overlap horizontally or vertically. The
  arrow points at the target's centre when that centre lies in the overlap and
  no other arrow uses that side of the target. When it would meet the outer sixth of
  that side, it bends twice instead, into the middle, if that keeps clear of the boxes and crosses no
  more arrows.
- **L-shape** (one bend) otherwise, choosing the variant that does not cross
  another node.
- **Z-shape** (two bends) through the midline between the two boxes, when both
  L-shapes would cross a node.
- **Around the boxes** when all of these, or a straight line, would cross a node, or come within
  6 px of its side or, side by side, of an earlier arrow. The
  arrow takes a lane between the boxes or outside them, 12 px or more from each, and
  meets either end on any side. Vellum compares the nearest ways above, between
  and below the two boxes, prefers the middle of a side, and takes the shortest,
  counting bends, other arrows, boundary lines and boundary names along the way as extra
  length. Crossing an arrow counts for more than a bend. The page grows when the arrow goes outside. If there is no way, it keeps the
  first shape and prints a warning. This holds for the first 50 such arrows in a drawing,
  and not for one with `from=` or `to=`.
- In a `context` view, an arrow between neighbouring columns leaves the outer
  box at the middle of its side and bends 32 px from the scope, or runs straight
  when it is level with the scope. Where several would share that bend, the next
  ones bend 14 px further out. The label sits between the outer box and the bends.
- An arrow crosses the line of a boundary or a group but does not run along it. It takes
  the next shape in this list, or moves until it is 12 px from the line. When neither is
  possible without crossing a box, it stays where it is. It moves off the side of a box in the same way.
- Bends are rounded. An arrow meets a person at the body, the head or the
  shoulder, never in the empty space beside the head.
- Where two arrows still cross, the level one hops over the upright one in an arc 12 px wide.
  Crossings less than 18 px apart share one. There is no arc within 12 px of a bend or 18 px of
  an arrowhead, and a label keeps off arcs where another spot is clear.
- `from=` and `to=` force the sides. Perpendicular sides give an L, opposite
  sides a Z, and the same side a U that runs 20 px outside it. When that shape
  would run through either box, the arrow leaves its side, goes around the
  boxes 20 px clear of them and enters the target side from outside; if it
  still has to cross one of them, Vellum prints a warning.
- When several arrows use the same side of a box, their attachment points are
  spread evenly over its middle two thirds, symmetric about its centre (two
  arrows sit at 1/6 and 5/6, three at 1/6, 1/2 and 5/6), ordered by where the
  other end is. Of those with one bend that turn the same way, the one that turns first
  is nearest to where they turn, so they don't cross.

## Labels

The label is the description followed by `[tech]`. It is wrapped to at most
180 px, narrower on a short horizontal segment. It is placed on the longest
segment, moved aside or along it if it would cover a node, an earlier label, another arrow
or the arrowhead, and drawn on a white background. With no spot off the other arrows it
covers one, with the warning `label of a -> b covers the arrow c -> d`, unless both join
the same boxes. A drawing of more than 200 arrows does not look for one. On an arrow that crosses up to eight
boxes, it goes between two of them where there is room. A label never sits across a
boundary line, and its background touches no line of a box or a boundary where another
spot is clear. When a label would touch the boxes at the ends of a level segment, with 60 to
180 px left between them after the padding, it is wrapped to fit there and stands above or below the line, unless that
breaks a word. The label of an arrow that crosses a boundary stays outside it, on the
arrow's part there. When the gap there is too small for it, Vellum makes the gap just
large enough and moves everything beyond it along, so `gap=150` can be drawn as
`gap=170`. It says so in a warning if one of the two boxes is placed. It does this for
an arrow from a person, between two unplaced boxes, and where one box is placed against
the other. Any other label goes inside the boundary when it does not fit outside. When
`gap=` is left out, the gap is 180 px beside a box, or 150 px where that does not
fit, and 100 px above or below one. Each boundary line between the two adds 80 px, if there is
room, so the gap is measured from the outline. It grows without a warning, for the label of any
straight arrow between the two boxes, and what is placed against the moved box follows it.
The text then stays 28 px from a boundary line and from the box outside it, or 20 px when
that keeps the gap from growing, where a written gap may leave 10 px, and gaps across the same line grow together. Boxes placed only `below`, or only
`above`, boxes that stand level get their middles level too, by growing gaps that are left out. If
that would make boxes overlap, the room is made as for a written gap. When a
boundary around only one of the two boxes reaches the other box, or the boundary around
it, a gap that is left out grows, without a warning, until they are 80 px apart. A label keeps off a boundary's
name, and covers it, with a warning, only when it has no other clear spot. An arrow
may run through the name; only one that goes around a box looks for a way past it.

## Adding a word to the language

Every keyword is a word that can no longer be an id, so a new one would break the
files that use it. Match a new word by its position instead, as the grammar does for
view kinds (`context`, `containers`), and leave it an `ID` token.

## When errors are reported

The grammar accepts more than the language does. Syntax errors come from the
parser, one per broken statement: after an error the parser skips to the next
line that starts a statement (a keyword, `}` or an id not followed by `=`), so
every broken line is reported and the lines after it add no errors of their
own. A `#` comment at the start of a line or a `/* */` comment is one error,
at its first character, and the parser reads past it. A statement that cannot
stand in a block is `only containers, placement and arrows can go inside a system`, `only components
and arrows can go inside a container` or `only placement, hide and arrows can go inside a
view` when a later `}` closes the block, and `missing '}' to close system 's'`
(or `container 'c'`, or `'view context s'`) when none does. Every rule of the language that the grammar cannot express (unique and declared
ids, attribute names and values, quoting, escapes, empty names and
descriptions, themes, repeated arrows, placement targets and cycles,
relationship endpoints, view kinds and scopes, the `gap` limit) is checked once the syntax is clean and reported at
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
and nothing refers to that id, the one error is at the
declaration, `3 references use 'catalog', not 'catalo'` with the hint
`rename it 'catalog'`, and each reference gets a note,
`declared as 'catalo' on line 21`. Otherwise the error is at the first reference,
`unknown element 'redaer', used 2 times`, with a note at each of the others, and the
near miss's declaration gets a note too, `used as 'redaer' on lines 3 and 4`. An unknown element with no near miss
has the hint `declare it with person, system, container or component`. A near miss differs
by at most a third of its letters, so `backend` is not one of `backend_db`. When two declared ids are
equally near, or one id is the near miss of two names, neither is blamed. What an id
declared twice is used for adds no errors, since either element may be meant.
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
| `gap=-60` | `numbers can't be negative` |
| a NUL character | `unexpected character U+0000` |
| `gap 20` | `missing '=' after 'gap'` |
| `desc= right-of b` | `expected a value after 'desc='` |
| `system s "S" {` with no `}` | `missing '}' to close system 's'` |
| `person p "P"` inside a system closed later | `only containers, placement and arrows can go inside a system` |
| `right of b` | `unknown keyword 'right'`, did you mean `right-of` |
| `gap=20px` | `a number takes no unit`, hint `write 20` |
| `person a "A" x=200` | `a person has no 'x'; expected desc or color` |
| `person 1a "A"` | `an id must start with a letter or '_'` |
| `rigt-of b` | `unknown keyword 'rigt-of'`, did you mean `right-of` |
| `# note` | `unexpected character '#'`, did you mean `//` |
| `/* note */` | `unexpected '/*'; comments start with '//'` |
| `person a "A"` twice | `'a' is already declared on line 1` |
| `desc="x" desc="y"` | `'desc' is already set` |
| `person a "A" below a` | `'a' cannot be placed against itself` |
| `below a above a` | `'b' is already placed on the y axis`, at `above` |
| `person a "A" tech="x"` | `a person has no 'tech'; expected desc or color` |
| `theme persn` | `unknown kind 'persn'; expected person, system, container or component` |
| `x: 120` | `'x:' is not a placement; use right-of, left-of, above, below or an align- word` |
| `theme person` | `expected an attribute after 'theme person'` |
| `theme person color=#222` after `theme person color=#111` | `person is already themed on line 1` |
| `a -> b "x"` twice | `a -> b "x" is already drawn on line 3` |
| `person a ""` | `the name is empty` |
| `a -> b ""` | `the description is empty` |
| `"A\q"` | `unknown escape '\q'; use \" or \\` |
| `desc=hello` | `desc takes text in quotes`, hint `write "hello"` |
| `color=yellow` | `unknown color 'yellow'; expected green, blue, orange, red, purple, teal, magenta, brown, grey or #rrggbb` |
| `color="#fff"` | `color takes a value without quotes`, hint `write #fff` |
| `gap=20000` | `gap must be at most 10000` |
| `component x "X"` outside a container | `a component goes inside a container` |
| `component x "X" shape=box` | `a component has no 'shape'; expected desc, tech or color` |
| `s -> c "x"` for a container `c` of system `s`, in a file with views | `'s' contains 'c'; no arrow can join them` |

In these, `s` is a system with a container `c`, and `p` is a person:

| Source | Message |
|---|---|
| `group "A" { c }` with a container or a group in it | `only people, systems, placement and arrows can go inside a group` |
| `group "A"` twice | `group "A" is already declared on line 4` |
| `view` alone on a line | `expected landscape, context, containers or components after 'view'` |
| `view container s` | `unknown view 'container'; expected landscape, context, containers or components`, did you mean `containers` |
| `view context` | `expected a system after 'view context'` |
| `view context c` | `'c' is a container; a context view takes a system` |
| `view landscape s` | `a landscape view takes no scope` |
| `view context s` twice | `view context s is already declared on line 12` |
| `p` alone in a view | `expected a placement or '->' after 'p'` |
| `p -> c "x"` in a view | `an arrow in a view takes no description`, hint `write the arrow outside the view` |
| `p -> c` in a view | `expected from= or to= for p -> c` |
| `hide s` in `view context s` | `'s' is what the view shows; it cannot be hidden` |
| `hide p` outside a view | `hide goes inside a view` |

A misspelt keyword is suggested only where that keyword can stand: a statement
keyword at the start of a statement, a placement keyword after a person or a
container, or after an element's id in a view.

Warnings do not stop the drawing. A view line that names what its view does not draw is
left out and gets one, so that deleting an arrow never breaks a finished file: `'p' is not
in this view; no arrow joins it to a container of 's'`, `'c' is not in this view` for one
inside another box, `'p' is hidden on line 14`, `no arrow p -> c in this view`, or `place against a
container of 's', not the system` for the box the view looks inside. Arrows and labels get
no warning in a drawing where nothing is placed, since that is their one cause. A
declared placement gets `'c' is placed against 'p', but no drawing shows both` at `p`. A line in the
braces of 'api' gets `'p' is not in the components drawing of 'api'`, or `'api' has no components
drawing to place 'p' in`. `gap=150 is too small for
the label of a -> b; drawn as gap=180` is reported at the line that places the box. `no room for the arrow a -> b` is reported
at a `gap=0` between two elements an arrow joins, `the components of 'c' are not
drawn; add view components c` at a container whose components have no view, `the
containers of 's' are not drawn; add view containers s` at a system (both only past the
limit of 50 views),
`arrows that join 's' itself are not drawn; add view context s` once for each system, at the
first arrow no view draws, and
`'s' has no containers` or `'c' has no components` at the scope of a view with
nothing inside. A group with no members, or one past the limit of 50 views, gets a
warning too. Every other warning names the arrow it concerns and is reported
at that relationship, or at the view's line that sets its sides, and ends with
the view when the file has several, as in `in view containers s`: `arrow a -> c crosses 'b'`
when every route has to cross an element, and, when no clear place for the
label is left, `label of a -> c overlaps 'b'`, or `no clear spot for the label
of a -> c` when it meets only other labels or a boundary line.
