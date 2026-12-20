# Vellum

Vellum is a small declarative language for C4 container diagrams, compiled to SVG.
You say what each element is and where it sits relative to the others
(`right-of reader gap=230`). Vellum works out the coordinates, sizes each box from its
text, draws the software-system boundary and routes the relationships as
orthogonal dashed arrows with labels.

It is written in Python with an ANTLR 4 grammar, following Domain-Driven Design
with a ports-and-adapters (hexagonal) architecture, and was built test-first.
There are two front ends: a CLI that writes `.svg` files, and a Flask playground
with a live preview.

![MangaHub reference](docs/reference/mangahub.png)

*The reference diagram that `examples/mangahub.c4` reproduces.*

## Install

You need Python 3.12 or later. Java is only needed to regenerate the parser,
because the generated code is committed.

```sh
python -m venv .venv
.venv/bin/pip install -e '.[dev]'
```

This installs the `vellum` command into `.venv/bin`.

Development tasks:

```sh
make test        # pytest
make lint-arch   # import-linter: layer and independence contracts
make gen         # regenerate vellum/adapters/antlr/generated from Vellum.g4 (needs Java)
```

## CLI

```sh
vellum build examples/mangahub.c4 -o mangahub.svg   # write an SVG file
vellum build examples/mangahub.c4 > mangahub.svg    # or write to stdout
vellum check examples/mangahub.c4                   # validate without writing SVG
vellum serve --port 5000 --host 127.0.0.1           # start the playground
```

`python -m vellum ...` works the same way.

Errors go to stderr as `file:line:col: error: message`, followed by the source
line with carets under the problem and, where one exists, a "did you mean"
suggestion:

```
bad.c4:2:28: error: unknown element 'redaer'
person admin "Admin" below redaer
                           ^^^^^^
  did you mean 'reader'?
```

Warnings (for example, a route that has to cross a node) are printed as
`file: warning: ...` and do not stop the build.

Exit codes: `0` success (warnings allowed), `1` errors in the source, `2` the
file could not be read.

## Playground

`vellum serve` starts a local web page with an editor on the left and the rendered
diagram on the right. It is preloaded with the MangaHub example. The preview
updates 300 ms after you stop typing. Errors and warnings are listed under the
editor with their snippets and suggestions, and clicking an error moves the
cursor to its line and column.

The page talks to one endpoint, which you can also call directly:

```
POST /compile  {"source": "..."}
200 {"svg": "<svg ...>", "warnings": [...]}
422 {"errors": [{"message", "line", "col", "snippet", "suggestion"}]}
400 for a body without a "source" string
```

## Language reference

A file is a sequence of statements. Newlines and indentation do not matter.
Comments start with `//` and run to the end of the line (`#` is reserved for
colors).

Lexical elements:

| Token | Form | Example |
|---|---|---|
| identifier | letter or `_`, then letters, digits, `_` | `backend_db` |
| string | double-quoted; `\"` and `\\` escapes | `"Go, Gin"` |
| number | digits with an optional fraction | `140`, `12.5` |
| color | `#` then 3 or 6 hex digits | `#2f62b8` |

### Statements

| Statement | Form |
|---|---|
| theme | `theme KIND attribute*` |
| person | `person ID "Name" (attribute \| placement)*` |
| container | `container ID "Name" (attribute \| placement)*` |
| system | `system ID "Name" attribute* { container* }` (the block is optional) |
| relationship | `SOURCE -> TARGET "Description" attribute*` |

Ids are unique across persons, systems and containers. A container written
inside a `system { ... }` block belongs to that system and is drawn inside its
boundary. Statements may refer to elements declared later in the file.

### Attributes

An attribute is `name=value`. Each declaration kind accepts only its own
attributes, each at most once. Anything else is an error with a suggestion.

| Attribute | On | Value | Meaning |
|---|---|---|---|
| `desc` | person, container, system | string | Description, wrapped under the name |
| `tech` | container | string | Technology, shown as `[Container: tech]` |
| `tech` | relationship | string | Technology, shown as `[tech]` under the label |
| `shape` | container | `box` (default), `terminal`, `browser`, `database` | Container shape |
| `color` | person, container, system, theme | `#rgb` or `#rrggbb` | Stroke and text color |
| `from` | relationship | `top`, `bottom`, `left`, `right` | Side of the source the arrow leaves |
| `to` | relationship | `top`, `bottom`, `left`, `right` | Side of the target the arrow enters |

### Themes

`theme person color=#3b7a1e` colors every element of that kind. The kinds are
`person`, `container` and `system`. An inline `color=` on an element overrides
its theme. Without either, persons are green (`#3b7a1e`) and containers and
systems are blue (`#2f62b8`).

Every element has a white fill, with its stroke and text in its color.
Relationships are always dark grey (`#444444`) dashed lines with an open chevron, and labels are
dark grey (`#444444`) text on a white background.

### Placement

Persons and containers are placed relative to each other. Systems are not
placed: a boundary is the bounding box of its containers plus 80 px of padding.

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

- `gap` defaults to 100 and may be at most 10000.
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

### Relationships

`source -> target "Description" tech="..." from=SIDE to=SIDE`

Both ends must be persons or containers, and an element cannot relate to
itself. Routing is automatic:

- **Straight**, when the two boxes overlap horizontally or vertically. The
  arrow points at the target's centre when that centre lies in the overlap and
  no other arrow uses that side of the target.
- **L-shape** (one bend) otherwise, choosing the variant that does not cross
  another node.
- **Z-shape** (two bends) through the midline between the two boxes, when both
  L-shapes would cross a node. If every option crosses a node, Vellum keeps the
  first L and prints a warning.
- `from=` and `to=` force the sides. Perpendicular sides give an L, opposite
  sides a Z, and the same side a U that runs 20 px outside it.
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

### Grammar

The full grammar is [`vellum/adapters/antlr/Vellum.g4`](vellum/adapters/antlr/Vellum.g4).
In short:

```antlr
diagram          : statement* EOF ;
statement        : themeDecl | personDecl | containerDecl | systemDecl | relationshipDecl ;
themeDecl        : 'theme' kind=('person' | 'container' | 'system' | ID) attribute* ;
personDecl       : 'person' ID STRING property* ;
containerDecl    : 'container' ID STRING property* ;
systemDecl       : 'system' ID STRING attribute* ( '{' containerDecl* '}' )? ;
relationshipDecl : source=ID '->' target=ID STRING attribute* ;
property         : attribute | placement ;
attribute        : ID '=' value ;
value            : STRING | ID | NUMBER | HEX ;
placement        : AXIS NUMBER | AXIS? relation ;
relation         : direction ID gap? | alignment ID ;
direction        : 'right-of' | 'left-of' | 'above' | 'below' ;
alignment        : 'align-left' | 'align-right' | 'align-center'
                 | 'align-top' | 'align-bottom' | 'align-middle' ;
gap              : 'gap' '=' NUMBER ;
```

## Example: MangaHub

[`examples/mangahub.c4`](examples/mangahub.c4) reproduces the reference diagram
above:

```
// themes apply by element kind; inline color= overrides
theme person    color=#3b7a1e
theme container color=#2f62b8
theme system    color=#2f62b8

person reader "Reader" desc="Tracks manga and chats."
person admin  "Admin"  desc="Publishes chapter counts." below reader gap=320

system mangahub "MangaHub" {
  container tui "TUI client" tech="Go, tview" shape=browser
      desc="Lets readers browse, track progress, chat, and get alerts."
      right-of reader gap=230
  container release "Release CLI" tech="Go" shape=terminal
      desc="Posts a new chapter count as the admin." right-of admin gap=230
  container backend "Backend" tech="Go, Gin" shape=terminal
      desc="Serves the REST API and pushes progress, alerts, and chat."
      x: right-of tui gap=190   y: below tui gap=80
  container redis "Redis" tech="Redis" shape=database
      desc="Caches manga details for 30 seconds."
      x: right-of backend gap=200  y: align-top tui
  container catalog "Catalog service" tech="Go, gRPC" shape=terminal
      desc="Owns manga data and serves it over gRPC." right-of backend gap=200
  container backend_db "backend.db" tech="SQLite" shape=database
      desc="Stores users, library entries, and chat history."
      x: right-of release gap=274  y: below backend gap=80
  container catalog_db "catalog.db" tech="SQLite" shape=database
      desc="Stores the manga catalog." below catalog gap=80
}

reader  -> tui        "Uses the terminal UI"
admin   -> release    "Runs releases with"
tui     -> backend    "Calls the API and receives progress, alerts, and chat"
                      tech="HTTP :8080, TCP :9090, UDP :9091, WS" from=right to=top
release -> backend    "Publishes a chapter release via" tech="HTTP, admin JWT"
                      from=right to=bottom
backend -> redis      "Caches manga details in" tech="Redis protocol" from=top to=left
backend -> catalog    "Queries and updates manga" tech="gRPC :9092, 2 s deadline"
backend -> backend_db "Reads and writes" tech="SQL"
catalog -> catalog_db "Reads and writes" tech="SQL"
```

```sh
vellum build examples/mangahub.c4 -o mangahub.svg
```

## Project layout

```
vellum/domain/model     C4 model aggregate, entities, value objects, invariants
vellum/domain/layout    placement solver, orthogonal router, geometry, scene
vellum/application      CompileDiagram and CheckDiagram use cases, ports, DTOs, translators
vellum/adapters/antlr   grammar, generated parser, Language -> Model translator, diagnostics
vellum/adapters/svg     SVG renderer (frozen contract: docs/svg-contract.md)
vellum/adapters/text    estimated text measurement
vellum/adapters/cli     vellum build / check / serve
vellum/adapters/web     Flask playground
vellum/bootstrap.py     composition root
```

See [`docs/report.md`](docs/report.md) for the design, the architecture and the
test strategy.
