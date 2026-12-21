# Vellum

Vellum is a small declarative language for C4 container diagrams, compiled to SVG.
You say what each element is and where it sits relative to the others
(`right-of reader gap=230`). Vellum works out the coordinates, sizes each box from its
text, draws the software-system boundary and routes the relationships as
orthogonal dashed arrows with labels.

It is written in Python with an ANTLR 4 grammar, following Domain-Driven Design
with a ports-and-adapters (hexagonal) architecture, and was built test-first.
There are two front ends: a CLI that writes `.svg` files, and a FastAPI playground
with a live preview.

![MangaHub reference](docs/reference/mangahub.png)

*The reference diagram that `examples/mangahub.c4` reproduces.*

## Install

You need Python 3.12 or later. Java is only needed to regenerate the parser,
because the generated code is committed.

```sh
python -m venv .venv
.venv/bin/pip install -e '.[dev]'
.venv/bin/vellum serve
```

This installs the `vellum` command into `.venv/bin` and starts the playground
at http://localhost:5050.

Development tasks:

```sh
make test        # pytest
make lint-arch   # import-linter: layer and independence contracts
make gen         # regenerate the Python parser and the JS lexer from Vellum.g4 (needs Java)
```

## CLI

```sh
vellum build examples/mangahub.c4 -o mangahub.svg   # write an SVG file
vellum build examples/mangahub.c4 > mangahub.svg    # or write to stdout
vellum check examples/mangahub.c4                   # validate without writing SVG
vellum serve --port 5050 --host 127.0.0.1           # start the playground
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

The page talks to these endpoints, which you can also call directly:

```
GET  /example  200 {"source": "..."}
GET  /language 200 {"statements", "attributes", "placement", "relationship_arrow", "theme_targets"}
POST /compile  {"source": "..."}
200 {"svg": "<svg ...>", "warnings": [...],
     "summary": {"people", "systems", "containers", "relationships"}}
422 {"errors": [{"message", "line", "col", "snippet", "suggestion"}]}
400 for a body without a "source" string
```

## Playground development

The playground's frontend lives in `web/`: TypeScript modules (`strict`), CodeMirror 6
and a stylesheet, type-checked by `tsc` and bundled by esbuild. The bundle is not
committed. Build it once after checking out, and again after changing anything in
`web/src/`:

```sh
make web-build   # npm ci, tsc --noEmit and esbuild, into vellum/adapters/web/static/dist/ (needs Node)
```

`web/src/api.ts` types the JSON of `/example`, `/language` and `/compile`; keep it
in step with the FastAPI adapter.

Without the bundle, the page tells you to run `make web-build`. The highlighter
uses the JavaScript lexer that `make gen` writes to `web/src/generated/` (typed by
`web/src/generated.d.ts`), so a grammar change reaches the editor after `make gen`
and `make web-build`.

## Language

A Vellum file declares people, containers and systems, places each one relative
to the others, and lists the relationships between them:

```
person reader "Reader" desc="Tracks manga and chats."

system mangahub "MangaHub" {
  container tui "TUI client" tech="Go, tview" shape=browser
      right-of reader gap=230
  container backend "Backend" tech="Go, Gin" shape=terminal
      x: right-of tui gap=190   y: below tui gap=80
}

reader -> tui     "Uses the terminal UI"
tui    -> backend "Calls the API" tech="HTTP :8080" from=right to=top
```

The full language is described in [`docs/language.md`](docs/language.md), and
the grammar is [`vellum/adapters/antlr/Vellum.g4`](vellum/adapters/antlr/Vellum.g4).
[`examples/mangahub.c4`](examples/mangahub.c4) reproduces the reference diagram
above:

```sh
vellum build examples/mangahub.c4 -o mangahub.svg
```

## Docker

The image builds the playground frontend and serves it on port 5050:

```sh
docker build -t vellum .
docker run --rm -p 5050:5050 vellum
```

Then open http://localhost:5050. CI builds the same image on every push and
pull request, and publishes it to `ghcr.io/<owner>/vellum` on pushes to `main`.

## Project layout

```
vellum/domain/model     C4 model aggregate, entities, value objects, invariants
vellum/domain/layout    placement solver, orthogonal router, geometry, scene
vellum/application      CompileDiagram and CheckDiagram use cases, ports, DTOs, translators
vellum/adapters/antlr   grammar, generated parser, Language -> Model translator, diagnostics
vellum/adapters/svg     SVG renderer (frozen contract: docs/svg-contract.md)
vellum/adapters/text    estimated text measurement
vellum/adapters/cli     vellum build / check / serve
vellum/adapters/web     FastAPI playground
vellum/bootstrap.py     composition root
```

See [`docs/report.md`](docs/report.md) for the design, the architecture and the
test strategy.
