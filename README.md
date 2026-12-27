# Vellum

Try it at https://vellum-c4.up.railway.app

Vellum is a small declarative language for C4 context, container and component
diagrams, compiled to SVG.
You say what each element is and where it sits relative to the others
(`below backend`). Vellum works out the coordinates, sizes each box from its
text, draws the boundaries and routes the relationships as orthogonal dashed
arrows with labels. One file is one model, drawn at every level it describes.

It is written in Python with an ANTLR 4 grammar, following Domain-Driven Design
with a ports-and-adapters (hexagonal) architecture, and was built test-first.
There are two front ends: a CLI that writes `.svg` files, and a FastAPI site
with a landing page, docs and a playground with a live preview.

![MangaHub reference](docs/reference/mangahub.png)

*The diagram that `tests/fixtures/mangahub-reference.c4` has to reproduce.*

## Install

You need Python 3.12 or later, and Node for the playground. Java is only needed to regenerate the parser,
because the generated code is committed.

```sh
python -m venv .venv
.venv/bin/pip install -e '.[dev]'
make web-build
.venv/bin/vellum serve
```

This installs the `vellum` command into `.venv/bin` and serves the site at
http://localhost:5050, with the playground at http://localhost:5050/playground.

Development tasks:

```sh
make test        # pytest
make lint-arch   # import-linter: layer and independence contracts
make web-build   # bundle the frontend (see "Web development")
make web-test    # node --test on the pure TypeScript modules in web/src/core/
make gen         # regenerate the Python parser and the JS lexer from Vellum.g4 (needs Java)
```

## CLI

```sh
vellum build examples/mangahub.c4 -o diagrams  # one SVG file for each drawing, in a directory
vellum build examples/mangahub.c4 --view context-mangahub -o context.svg  # or pick one
vellum build examples/mangahub.c4 --view context-mangahub > context.svg   # or write it to stdout
vellum check examples/mangahub.c4              # validate without writing SVG
vellum serve --port 5050 --host 127.0.0.1      # serve the site
```

A view's key is its kind and scope, and its file is the source's name and that
key. The third command writes `mangahub-context-mangahub.svg`,
`mangahub-containers-mangahub.svg` and `mangahub-components-backend.svg`, and
creates the directory if needed. A file with several views, built with neither a
directory nor `--view`, is an error that lists the keys:

```
vellum: examples/mangahub.c4 has 3 views; pick one with --view, or write them all with -o DIR
  context-mangahub
  containers-mangahub
  components-backend
```

`python -m vellum ...` works the same way.

Errors go to stderr as `file:line:col: error: message`, followed by the source
line with carets under the problem and, where one exists, a "did you mean"
suggestion:

```
bad.c4:2:28: error: unknown element 'redaer'
person admin "Admin" below redaer
                           ^^^^^^
  did you mean 'reader' (line 1)?
bad.c4:1:8: note: used as 'redaer' on line 2
```

Notes follow the errors as `file:line:col: note: message`: the place an error
concerns, such as the declaration a misspelt name is close to.

Warnings (for example, an arrow that has to cross an element) are printed as
`file:line:col: warning: message` at the relationship they concern, with its
source line, and do not stop the build.

Exit codes: `0` success (warnings allowed), `1` errors in the source, `2` the
file could not be read, the output could not be written, or the view was not
picked or does not exist.

## Web

`vellum serve` serves these pages:

| Route | Page |
|---|---|
| `/` | landing page |
| `/playground` | editor beside the live drawing, preloaded with MangaHub |
| `/docs` | the language reference, rendered from [`docs/language.md`](docs/language.md) |
| any other path | 404 page; an unhandled error serves a static 500 page |

In the playground the drawing updates 300 ms after you stop typing. Errors are
underlined in the editor and listed with their suggestions; clicking one moves
the cursor to it. Share copies a link with the source compressed into its
`#s=` fragment, so nothing is stored on the server. How every page looks and
behaves, including the keyboard shortcuts, is in
[`docs/design.md`](docs/design.md).

The pages talk to these endpoints, which you can also call directly:

```
GET  /healthz  200 {"status": "ok"}
GET  /example  200 {"source": "..."}
GET  /language 200 {"statements", "attributes", "placement", "relationship_arrow", "theme_targets",
                   "blocks", "nested", "views"}
POST /compile  {"source": "..."}
200 {"drawings": [{"key": "context-mangahub", "label": "Context", "svg": "<svg ...>",
                   "summary": {"people", "systems", "containers", "relationships", "components"}}],
     "warnings": [...]}
422 {"errors": [{"message", "line", "col", "snippet", "suggestion"}]}
400 for a body without a "source" string
413 for a source over 50 KB
```

## Web development

The frontend lives in `web/src/`: one entry per page (`landing/`, `playground/`,
`docs/`), modules shared by the landing hero and the playground (`shared/`),
pure modules without DOM (`core/`), and `tokens.css`, the only place colours
are defined. It is TypeScript (`strict`) with CodeMirror 6, type-checked by `tsc`
and bundled by esbuild; there is no UI framework. Pages are Jinja2 templates in
`vellum/adapters/web/templates/`. The bundle is not committed. Build it once after checking out, and again after changing anything in
`web/src/`:

```sh
make web-build   # npm ci, tsc --noEmit and esbuild (web/scripts/build.ts), into vellum/adapters/web/static/dist/ (needs Node)
make web-test    # unit tests in web/test/ (needs Node 24 for type stripping)
```

The build names each file by a hash of its content and writes
`dist/manifest.json`, mapping `landing/main.js` and the like to those names. Templates
link the bundles through `{{ asset('landing/main.js') }}`, never a `/static/dist/` path.
The server re-reads the manifest when a rebuild changes it, sends hashed files
`Cache-Control: public, max-age=31536000, immutable` and pages and other static
files `no-cache`, so a plain reload picks up a rebuild.

`web/src/shared/api.ts` types the JSON of `/example`, `/language` and `/compile`; keep it
in step with the FastAPI adapter.

Without the bundle, the playground tells you to run `make web-build`. The highlighter
uses the JavaScript lexer that `make gen` writes to `web/src/generated/` (typed by
`web/src/generated.d.ts`), so a grammar change reaches the editor after `make gen`
and `make web-build`.

## Language

A Vellum file declares people, systems, containers and components, with the
relationships between them beside the boxes they join:

```
person reader "Reader" desc="Tracks manga and chats."

system mangahub "MangaHub" {
  container tui "TUI client" tech="Go, tview" shape=browser
  reader -> tui "Uses the terminal UI"

  container backend "Backend" tech="Go, Gin" shape=terminal
  tui -> backend "Calls the API" tech="HTTP :8080"

  container db "backend.db" tech="SQLite" shape=database below backend
  backend -> db "Reads and writes" tech="SQL"
}
```

A file needs no view: Vellum draws a context, the containers of each system and the
components of each container that has any. It arranges the boxes, and a placement such as
`below backend` moves the ones you want elsewhere. A group around the systems of a company
adds a landscape, as in [`examples/shop.c4`](examples/shop.c4).

The full language is described in [`docs/language.md`](docs/language.md), and
the grammar is [`vellum/adapters/antlr/Vellum.g4`](vellum/adapters/antlr/Vellum.g4).
The rules for layout, routing and error reporting are in
[`docs/internals.md`](docs/internals.md).
[`examples/mangahub.c4`](examples/mangahub.c4) is a whole system written this way.
[`tests/fixtures/mangahub-reference.c4`](tests/fixtures/mangahub-reference.c4) places
every box by hand in views, after the diagrams in [`docs/reference/`](docs/reference/).

## Docker

The image builds the frontend and serves the site on port 5050:

```sh
docker build -t vellum .
docker run --rm -p 5050:5050 vellum
```

Then open http://localhost:5050. CI builds the same image on every push and
pull request, and publishes it to `ghcr.io/<owner>/vellum` on pushes to `main`.

## Deployment

The site runs on Railway as one instance built from the `Dockerfile`. Each push to
`main` is deployed once CI passes, and goes live when `GET /healthz` answers.

The service needs two variables:

- `PORT=5050`, the port the image serves on, which Railway checks.
- `FORWARDED_ALLOW_IPS=*`, so that link previews use the `https` address Railway
  forwards. Set it only behind a proxy.

To roll back, open the three-dot menu of an earlier deployment in the Railway
dashboard, or revert the merge on `main`.

## Project layout

```
vellum/domain/model     C4 model aggregate, entities, value objects, invariants
vellum/domain/layout    placement solver, orthogonal router, geometry, scene
vellum/application      CompileDiagram and CheckDiagram use cases, ports, DTOs, translators
vellum/adapters/antlr   grammar, generated parser, Language -> Model translator, diagnostics
vellum/adapters/svg     SVG renderer (frozen contract: docs/svg-contract.md)
vellum/adapters/text    estimated text measurement
vellum/adapters/cli     vellum build / check / serve
vellum/adapters/web     FastAPI pages (Jinja2 templates) and JSON API
vellum/bootstrap.py     composition root
```

See [`docs/report.md`](docs/report.md) for the design, the architecture and the
test strategy.
