# Live demo script

Three minutes in the playground, at the "Live demo" slide. It uses the online shop
from the slides, and shows the two things they promise: one file draws every
diagram, and the compiler explains each mistake.

## Before the demo

| What | How | Wait for |
|---|---|---|
| Site | `make web-build`, then `.venv/bin/vellum serve` | http://localhost:5050/playground opens |
| Fallback | https://vellum-c4.up.railway.app/playground in a second tab | the same page, hosted |

1. Click the file name above the editor, type `shop` and press Enter, so the tab says `shop.c4`.
2. Select all and delete.
3. Copy the whole file below to the clipboard.
4. Zoom the browser until the back row can read the code.

```
person customer "Customer"

system shop "Online shop" {
  container web "Storefront" shape=browser
  customer -> web "Orders from"

  container api "Order API" {
    component cart "Cart"
    web -> cart "Adds items to"
    component checkout "Checkout"
    cart -> checkout "Goes to"
  }

  container db "Order database"
      shape=database below api
  checkout -> db "Saves orders in"
}
```

## Part 1: one file, every diagram (1.5 min)

| # | Do | Point out | Slide |
|---|---|---|---|
| 1 | Type the first five lines. The editor closes the braces and indents. | Keywords, names and text each get a colour, from a lexer generated from the same grammar. The drawing appears with no coordinates, and there are already two tabs, **Context** and **Containers**. | Lexer rules |
| 2 | Select all and paste the whole file | A third tab, **Components**, appears because the Order API has components. Containers are written inside the system, and components inside a container, as in the grammar. | Parser rules |
| 3 | Open **Containers** and point at `below api` | This is the only placement in the file. The solver works out every position from it. | The back end |
| 4 | Double-click `Online` on line 3, type `Shoe`, and open each tab | The name changes in all three diagrams from one edit. Undo it. | "The developer updates one file" |

## Part 2: mistakes (1 min)

Stay on **Containers**. An error waits while the cursor is on its line, so **press
the up arrow after each change**, read the message, then undo.

| # | Do | Message | Slide |
|---|---|---|---|
| 5 | Line 15: change `api` to `apo` | `unknown element 'apo'`, then `did you mean 'api' (line 7)?` | Static semantics: declared somewhere |
| 6 | Line 4: change `browser` to `circle` | `unknown shape 'circle'; expected box, terminal, browser or database` | Static semantics: known value |
| 7 | Line 4: delete `browser`, leaving `shape=` | `expected a value after 'shape='`, on line 4 | Why we need a token retyper, case 1 |

Step 7 is the one to explain: the next line starts with `customer ->`, and without
the token retyper the parser would take `customer` as the shape and report line 5.

While the file is broken, the last good drawing stays on screen, dimmed.

## Part 3: the output (30 s)

| # | Do | Point out | Slide |
|---|---|---|---|
| 8 | **Download**, then **SVG** | The result is a plain SVG file, `shop-containers-shop.svg`. | The back end |

If time is short, cut part 3 first, then step 6.

## If something goes wrong

- The page does not load: use the hosted site. If there is no network either, go
  back to the slide "With Vellum, the developer updates one file" and talk over it.
- No error shows: the cursor is still on the line with the mistake. Press the up arrow.
- The drawing stays dimmed: there is still an error, listed under the editor. Undo, or
  select all and paste the file again.
- The editor opens with an old file: the browser kept it. Select all and paste.
- Port 5050 is taken: `.venv/bin/vellum serve --port 5051`.

## Likely questions

- **Is the grammar LL(1)?** No. After a declaration an `ID` can start an attribute
  or a relationship on the same line, so the parser needs two tokens. ANTLR's
  ALL(*) looks ahead as far as it has to.
- **Why a token retyper and not a lexer rule?** A lexer rule sees characters, not the
  tokens around them. Whether an id is the first on its line and has an arrow or a
  placement word after it is only known once the tokens are there.
- **Why not end every statement at a newline?** The grammar would be simpler, but a
  long declaration could not wrap, as the database does on lines 14 and 15.
- **Which rules are not context-free?** The ones on the two static semantics slides.
  The semantic analyzer checks them after parsing, and reads declarations before
  relationships, so an element can be used before it is declared.
- **Is there an intermediate code stage?** Not a separate one. The semantic analyzer
  builds the intermediate representation while it checks the parse tree. It is a
  model of the software, not a list of instructions.
- **How does the placement solver work?** Each placement is a dependency on one axis.
  The solver takes them in topological order. The semantic analyzer has already
  rejected any circle.
- **What happens after a syntax error?** The parser skips to the next line that starts
  a statement, so one mistake gives one error and the later lines are still parsed.
- **Why ANTLR?** One grammar file generates the Python parser and the JavaScript lexer
  that colours the editor.
- **What are the limits?** The three on the "Limitations and future work" slide.
