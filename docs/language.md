# Vellum language reference

A `.c4` file lists people, systems and the arrows between them. Type it in the
playground and the drawing appears beside it. Download saves it as SVG or PNG.

On the command line, `vellum check shop.c4` looks for errors and
`vellum build shop.c4 -o shop.svg` draws it.

## First diagram

```
person customer "Customer"

system shop "Shop" {
  container web "Web app" tech="React" shape=browser
  container api "API" tech="Go"
  container db "Database" tech="Postgres" shape=database
}

customer -> web "Buys shoes in"
web -> api "Calls" tech="HTTPS"
api -> db "Reads and writes" tech="SQL"
```

- A system is a whole product.
- A container is a part of a system that runs on its own, such as an app or a
  database.
- A component is a part inside a container.

Each element has an id (`web`), which the rest of the file uses, and a name
(`"Web app"`), which the drawing shows. For a longer example, open Examples in the
playground and choose MangaHub.

## Elements and arrows

| Statement | Example |
|---|---|
| person | `person customer "Customer"` |
| system | `system shop "Shop" { ... }` |
| container | `container api "API" { ... }` |
| component | `component cart "Cart"` |
| arrow | `web -> api "Calls"` |
| group | `group "Company" { ... }` |
| theme | `theme person color=#3b7a1e` |
| view | `view context shop` |

- A system holds containers, a container holds components, and a group holds
  people and systems. The block in `{ }` is optional, except for a group.
- A component must be inside a container, and shows only in a `components` view.
  A container can stand outside a system.
- An id is made of letters, digits and `_`, and does not start with a digit. No
  two elements share one. These words cannot be ids: `person`, `system`,
  `container`, `component`, `group`, `theme`, `view`, `hide`, `above`, `below`
  and `gap`.
- Names and descriptions go in double quotes and cannot be empty. Inside them,
  write `\"` for a quote and `\\` for a backslash.
- An arrow needs a description. It cannot join an element to itself or to
  something that contains it. Two arrows the same way between the same elements
  need different descriptions.
- Statements can come in any order.
- Comments start with `//`.
- Line breaks matter in two places: start each arrow on a new line, and write
  `theme person` or `view context shop` on one line.

## Attributes

Write attributes after the name or description, and before any `{`.

| Attribute | On | Value |
|---|---|---|
| `desc` | person, system, container, component | text in quotes, shown under the name |
| `tech` | container, component, arrow | the technology, in quotes |
| `shape` | container | `box` (default), `terminal`, `browser` or `database` |
| `color` | person, system, container, component, theme | `#rgb` or `#rrggbb`, for the outline and the text |
| `from` | arrow | the side it leaves: `top`, `bottom`, `left` or `right` |
| `to` | arrow | the side it enters: `top`, `bottom`, `left` or `right` |

Arrows go around boxes where they can. If a warning says an arrow crosses a box,
move one of the boxes. Use `from` and `to` to choose the sides.

A theme colors every element of one kind: `person`, `system`, `container` or
`component`. A `color` on an element wins over its theme. Without either, people
are green and the rest is blue.

## Views

Use views to draw the same system at several levels of detail.

Without a view, the file is one drawing of its people and containers. Place each
one on the line that declares it, as in
`container api "API" tech="Go" right-of web gap=150`, and draw arrows to
containers, not to systems.

With views, each view is a drawing. Placement, `from` and `to` go inside the view,
and arrows can also join systems. Add these to the first diagram for two drawings:

```
view context shop

view containers shop {
  web right-of customer gap=230
  api right-of web gap=150
  db below api gap=120
  api -> db from=bottom to=top
}
```

| View | Shows |
|---|---|
| `view landscape` | every person and system, and containers outside a system |
| `view context shop` | the system as one box, and what it is joined to |
| `view containers shop` | its containers, and what they are joined to |
| `view components api` | a container's components, and what they are joined to |

You write each arrow once. In `view context shop`, `customer -> web` is drawn from
Customer to Shop, because Shop is the box that holds `web`. If you also write
`customer -> shop "Shops at"`, that arrow is drawn there instead.

Systems other than the one in view are marked external, and each gets its own
color.

| Line in a view | Meaning |
|---|---|
| `web right-of customer gap=230` | place an element |
| `hide customer` | leave out an element and its arrows |
| `web -> api from=right to=left` | choose the sides of an arrow |

A line can only name what the view shows. A file has at most 50 views, and at most
5000 arrows over all of them.

On the command line, give a directory to get one file per view:
`vellum build shop.c4 -o drawings`.

## Groups

To draw a company's systems in one picture, use `view landscape`. A group puts a dotted box around the people and systems that belong together, such
as those of one company, and only that view shows it.

```
person buyer "Buyer"

group "Shoe company" {
  person agent "Support agent"
  system store "Online store"
}

buyer -> store "Orders shoes in"
agent -> store "Looks up orders in"

view landscape {
  store right-of buyer gap=300
  agent below store gap=120
}
```

A person or system is in at most one group, and a group cannot hold another.

## Placement

Place an element against another one, or at a coordinate.

| Placement | Meaning |
|---|---|
| `right-of web`, `left-of web` | beside it, level with its middle |
| `below web`, `above web` | under or over it, centered on it |
| `align-top web`, `align-middle web`, `align-bottom web` | level with that part of it |
| `align-left web`, `align-center web`, `align-right web` | in line with that part of it |
| `x: 120`, `y: 80` | at that coordinate |

- `gap=230` after `right-of`, `left-of`, `above` or `below` sets the space between
  the two boxes, in px. It is 100 if you leave it out, and at most 10000.
- Use `x:` and `y:` to place an element on both axes:
  `db x: right-of web gap=190 y: below web gap=80`.
- Place boxes against boxes, not against a system drawn as an outline:
  `web right-of customer`, not `shop right-of customer`. The outline sits 80 px
  outside its boxes, so leave more than 80 px between a box inside it and one
  outside.
- Boxes cannot overlap, and two elements cannot each be placed against the other.
- With nothing placed, Vellum arranges the boxes. Once you place one, others may
  move, so place every box in that drawing.
- If the space is too small for the label of an arrow from a person into a system,
  Vellum widens it and prints a warning.

## Errors and warnings

An error gives the line, the problem and often a fix. Syntax errors come first, so
fixing them can reveal others. A warning does not stop the drawing.
