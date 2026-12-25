# Vellum language reference

A `.c4` file lists people, systems and the arrows between them. As you type it in
the playground, the drawing appears beside it, and Download then saves it as SVG
or PNG.

If you prefer the command line, `vellum check shop.c4` looks for errors and
`vellum build shop.c4 -o drawings` writes its drawings to a directory.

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

This gives two drawings: Context, with the shop as one box, and Containers, with what
is inside it.

A system is a whole product, while a container is a part of it that runs on its
own, such as an app or a database. A component, in turn, is a part inside a
container.

Each element has an id (`web`), which the rest of the file uses, and a name
(`"Web app"`), which the drawing shows. For a longer example, open Examples in the
playground and choose MangaHub.

## Building it up

Work on one box at a time: add it, then draw its arrow. An arrow can stand in the same
braces, right below the box, so there is one place to look at. Vellum puts the boxes in a
row, so place only one that belongs elsewhere, against a box that is already there.

```
person customer "Customer"

system shop "Shop" {
  container web "Web app"
  customer -> web "Buys shoes in"

  container api "API"
  web -> api "Calls" tech="HTTPS"

  container db "Database" shape=database below api
  api -> db "Reads and writes" tech="SQL"
}
```

You can also start wider, with `customer -> shop` before the shop has any containers. Once
it has them, keep that arrow and add one to the container, in words that suit the closer
look:

```
person customer "Customer"

system shop "Shop" {
  container web "Web app"
  customer -> web "Picks sizes and pays in"
}
customer -> shop "Buys shoes in"
```

Context shows the arrow to the shop, and Containers the one to the web app. Until you add
the second one, the customer is missing from Containers. If the same words suit both, write only
the arrow to `web`, and Context draws it to the shop.

Boxes you have not placed are arranged for you and may move, while the placed ones stay
together. A person or another system appears beside the containers once an arrow joins it
to one of them, so placing a box against it works from then on. When two other systems are
joined to the same container, the one whose arrow comes first stands level with it and the
other below.

The placement on a declaration holds in every drawing that shows both boxes, and so do
`from` and `to` on an arrow. When a box belongs elsewhere in the drawing of a container's
components, place it on a line inside that container:

```
system shop "Shop" {
  container api "API" {
    component cart "Cart"
    component store "Store" below cart
    store -> db "Reads"
    db right-of store
  }
  container db "Database"
}
```

Inside a system, such a line is for the drawing of its containers, and inside a group for
the landscape. All of them replace what the declaration says. Add `gap`, `from` and `to`
only for what still looks wrong.

To draw a whole company, start with the people outside it, then add a [group](#groups) with
its systems and staff, and after that the systems of others. The group adds a landscape
drawing:

```
person customer "Customer"

group "Shoe company" {
  system shop "Shop"
  customer -> shop "Buys shoes in"

  person agent "Support agent" below shop
  agent -> shop "Looks up orders in"
}

system bank "Bank"
shop -> bank "Takes payments with"
```

If the people and systems are already there, keep those of the company next to each other
and put `group "Shoe company" {` above the first and `}` below the last. The playground
adds a `}` as soon as you type `{`, so move that one down.

## Elements and arrows

| Statement | Example |
|---|---|
| person | `person customer "Customer"` |
| system | `system shop "Shop" { ... }` |
| container | `container api "API" { ... }` |
| component | `component cart "Cart"` |
| arrow | `web -> api "Calls"` |
| group | `group "Company" { ... }` |
| theme | `theme person color=green` |
| view | `view context shop` |

A system holds containers, a container holds components, and a group holds people
and systems. You can leave out the block in `{ }` when there is nothing to put in
it, except for a group. A container can also stand outside a system, but a
component must be inside a container, and it shows only in a `components` view.

An id is made of letters, digits and `_`, but it cannot start with a digit.
Because the rest of the file refers to an element by its id, no two elements can
share one. These words cannot be ids: `person`, `system`, `container`,
`component`, `group`, `theme`, `view`, `hide`, `above`, `below` and `gap`.

Names and descriptions go in double quotes and cannot be empty. To use a quote or
a backslash inside them, write `\"` or `\\`.

An arrow always needs a description, and it cannot join an element to itself or to
something that contains it. If two arrows go the same way between the same
elements, give them different descriptions.

An arrow can stand anywhere but in a view, where the same line sets its sides, and
means the same everywhere. Statements can come in any order, except that the first system matters in a file with
[no view](#views), and comments start with `//`. Line breaks do not
matter either, except that `theme person` and `view context shop` each go on one
line.

## Attributes

Attributes go after the name or description, but before any `{`.

| Attribute | On | Value |
|---|---|---|
| `desc` | person, system, container, component | text in quotes, shown under the name |
| `tech` | container, component, arrow | the technology, in quotes |
| `shape` | container | `box` (default), `terminal`, `browser` or `database` |
| `color` | person, system, container, component, theme | a name, `#rgb` or `#rrggbb`, for the outline and the text |
| `from` | arrow | the side it leaves: `top`, `bottom`, `left` or `right` |
| `to` | arrow | the side it enters: `top`, `bottom`, `left` or `right` |

Arrows go around the boxes in their way. With `from` and `to` you choose the sides, and
the arrow then takes that path even across a box, with a warning.

The color names are `green`, `blue`, `orange`, `red`, `purple`, `teal`, `magenta`,
`brown` and `grey`. They are darker than the CSS colors, so that text is easy to read on
white.

A theme colors every element of one kind: `person`, `system`, `container` or
`component`. If an element has its own `color`, that wins over the theme. Without
either, people are green and everything else is blue.

## Views

Vellum draws the same system at several levels of detail, one drawing for each. Write the
people and systems first, and they are drawn as the context of the first system. Once a
system has containers, Vellum adds a containers drawing for it, and once a container has
components, a components drawing for that. A [group](#groups) adds a landscape. The context
is then about the first system that has containers. It shows everything else around that
one, joined to it or not, unless there is a landscape, which shows it all.

You rarely need to write a `view`. It is for what the rest of the language can't do: a
landscape without a group, a context of another system, placing a box in the context only,
and leaving a box out or choosing an arrow's sides in one drawing only.

```
view context shop {
  customer below shop
}
```

A view replaces the drawing of the same name, and the others stay. A context you write
replaces the one Vellum makes, whichever system it is about, and shows only what that
system is joined to. What a view says about a placement or an arrow's sides replaces what
the braces and the declaration say.

| View | Shows |
|---|---|
| `view landscape` | every person and system, and containers outside a system |
| `view context shop` | the system as one box, and what it is joined to |
| `view containers shop` | its containers, and what they are joined to |
| `view components api` | a container's components, and what they are joined to |

You write each arrow only once, and every view draws it between the boxes it
shows. In `view context shop`, for example, `customer -> web` is drawn from
Customer to Shop, because Shop is the box that holds `web`. If you also write
`customer -> shop "Shops at"`, that arrow is drawn there instead.

Every system other than the one in view gets its own color, so that you can tell them
apart.

| Line in a view | Meaning |
|---|---|
| `web right-of customer gap=230` | place an element |
| `hide customer` | leave out an element and its arrows |
| `web -> api from=right to=left` | choose the sides of an arrow |

Use `hide` for something the reader of that view doesn't need. It still shows in your
other views. The drawings always go from the widest to the closest, in any order you write
them.

A line that names something the view does not show, or the very thing it looks inside, is left out, with a warning. A file can have up to 50 views, with up
to 5000 arrows over all of them.

When a file has several drawings, give the command line a directory to get one file for
each, `vellum build shop.c4 -o drawings`, or pick one with `--view containers-shop`.

## Groups

A group is for people and systems that belong together, such as those of one company. It
adds a landscape, a drawing of every person and system, with a dotted box around the group.
The other drawings do not show groups. A placement line inside the group places a box in
the landscape only, also one from outside the group.

```
person buyer "Buyer"

group "Shoe company" {
  system store "Online store"
  buyer -> store "Orders shoes in"

  person agent "Support agent"
  agent -> store "Looks up orders in"
  agent below store gap=120
}
```

A person or system can be in only one group, and a group cannot hold another. The
people of a group share one color and its systems another, and each system outside
the groups gets its own, unless you write a `color`.

## Placement

You place an element against another one.

| Placement | Meaning |
|---|---|
| `right-of web`, `left-of web` | beside it, level with its middle |
| `below web`, `above web` | under or over it, centered on it |
| `align-top web`, `align-middle web`, `align-bottom web` | level with that part of it |
| `align-left web`, `align-center web`, `align-right web` | in line with that part of it |

After `right-of`, `left-of`, `above` or `below`, you can add `gap=230` to set the
space between the two boxes, in px, up to 10000. If you leave it out, the gap is
180 beside a box and 100 above or below one, or more when the label of an arrow between
the two needs it. When only one of the two is inside an outline, the gap you leave out is
measured from that outline, while one you write is measured from the box. To place an element on both axes at once, write two placements, as in `db right-of web gap=190 below web gap=80`.

In the containers view of `shop`, the shop is an outline, so place `web right-of customer`
there, not `shop right-of customer`. Since the outline
sits 80 px outside its boxes, and up to 12 px more beside a person, leave out `gap` between a box inside it and one
outside, or write one that reaches past the outline. Also, boxes cannot overlap, and two elements cannot each be placed
against the other.

Vellum arranges the boxes you don't place: people on the left, the rest in one row,
and external systems on the right, level with the boxes they are connected to. Place only the ones you want elsewhere. The others stay in the row and move
along when a placed box needs the room. If the
space outside a system is too small for the label of an arrow into or out of it,
Vellum can widen it, with a warning where you placed the box.

## Errors and warnings

An error gives the line, the problem and often a fix. Syntax errors come first, so
fixing them can reveal others. A warning, on the other hand, does not stop the
drawing.
