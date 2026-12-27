# Vellum: A Declarative Language for C4 Diagrams

Class project report.

## 1. Goal

C4 diagrams are usually drawn by hand in a vector editor, or written in
a text tool that either needs absolute coordinates or lays everything out
automatically and gives you little control. Vellum sits between those two options.
The author states what each element is and where it sits relative to its
neighbours (`right-of reader gap=230`, `align-top tui`). The compiler sizes
every box from its text, solves the positions, draws the boundaries and routes
the relationships. A file is one model, and its views draw it as system context,
landscape, container and component diagrams.

The acceptance target was a real diagram: the MangaHub container diagram in
`docs/reference/mangahub.png`. `tests/fixtures/mangahub-reference.c4` has to reproduce its
structure and style, though not its exact pixels. The context diagram and the
component diagram of its backend, in the same folder, were added as targets
with the views.

## 2. Language design

### 2.1 Principles

- **Declarative and relative.** Coordinates are derived, never written.
- **C4 vocabulary as keywords.** `person`, `system`, `container`, `component`,
  `group`, `theme` and `->` map one-to-one onto the ubiquitous language of the domain model, so a
  reader of the source and a reader of the model code use the same words.
- **One statement per element.** Everything about an element (name, technology,
  shape, description) is in its declaration, once, however many views show it.
  Its position is there too, unless the braces of what holds it give one for that drawing.
  Relationships are separate statements.
- **Newlines don't matter.** Long declarations can wrap freely, as they do in the
  MangaHub example.
- **Comments are `//`**, because `#` is taken by hex colors.
- **Errors should teach.** Every error has a line and column, the source line
  with carets under the problem, and, for near misses, a "did you mean"
  suggestion (keywords, ids, shapes, sides, attribute names).

### 2.2 Grammar

The grammar is [`vellum/adapters/antlr/Vellum.g4`](../vellum/adapters/antlr/Vellum.g4)
(ANTLR 4.13.2, pinned to the same version for the tool and the Python runtime).
The generated Python parser and the JavaScript lexer used by the playground are
committed, so neither the tests nor a grader need Java. The language itself is
described once, in [`docs/language.md`](language.md).

### 2.3 Why it needs LL(2)

Each declaration starts with a keyword, and a relationship starts with an
identifier. Choosing which statement comes next therefore takes one token. The
second token of lookahead is needed inside a declaration. A person or container
ends with `property*`, and a property may be an attribute that starts with `ID`.
When the parser sees an `ID` after a declaration, it cannot tell from that token
alone whether it is

- another attribute of the same declaration (`ID '='`, as in `desc="..."`), or
- the start of the next statement, a relationship (`ID '->'`).

```antlr
attribute        : ID '=' value ;
relationshipDecl : source=ID '->' target=ID STRING attribute* ;
```

The token after the `ID` settles it, so the decision is LL(2). ANTLR's ALL(*)
prediction handles this without changes to the grammar.

Keeping newlines insignificant was the reason for accepting LL(2). Making
newlines terminate statements would have made the grammar LL(1), but it would
have ruled out the wrapped multi-line declarations that the MangaHub example
relies on.

### 2.4 Semantics outside the grammar

The grammar accepts some things the language rejects. Unique and declared ids,
attribute names and values, placement targets and cycles, relationship
endpoints and the `gap` limit either need the whole file (an id may be used
before it is declared) or would make the grammar much larger. These checks
therefore run after parsing, in the parser
adapter and the domain model, and are still reported at the token they concern.
Overlaps can only be found after layout. The rules themselves are listed with
the statements they apply to in [`docs/language.md`](language.md).

## 3. Design decisions

| Decision | Alternatives | Why |
|---|---|---|
| Relative placement, resolved per axis by a topological solve | Force-directed or grid layout | The author controls the result. Deterministic output makes tests exact. Each axis is independent, so two placements compose. |
| One directional constraint also centers the other axis | Leave the other axis at 0 | `right-of reader` almost always means "beside, level with". It saves writing `align-middle` everywhere. |
| Boundary = members' bounding box + 80 px | Explicitly sized systems | Nothing extra to write. 80 px is less than the 140 px person-to-container gap, so persons stay outside. |
| Orthogonal routing: straight, then L, then Z, with side hints | General shortest-path routing | It covers C4 diagrams with a simple, testable algorithm. Hints (`from=`, `to=`) let the author override it where it matters. |
| Text measured by estimation (`0.55 em` per Latin glyph, `1 em` for East Asian wide glyphs, bold ×1.1) | Real font metrics | No font files and no native dependencies. Measuring sits behind the `TextLayout` port, so a real-metrics adapter can replace it. |
| Labels: description plus `[tech]`, wrapped to ≤ 180 px, white background | Labels along the line | The white background keeps the line from running through the text. Labels never straddle a boundary line; on an arrow that crosses one, the label sits on the source side. |
| `group "Name" { ... }` around people and systems, which makes a landscape and is drawn only there | Groups in every view; groups inside groups | C4's own landscape example groups by owner. The other views have a scope, whose boundary already says what belongs to what. |
| A gap too small for the label of an arrow from a person grows, with a warning | Label across the boundary line; label in narrow lines; label above the arrow | The label stays outside the system, on its arrow and with no word alone. Everything beyond the line moves by the same amount, so no two boxes come closer. |
| Where two arrows have to cross, the level one hops over the other in a solid arc | A gap in the line; a warning | Lines are dashed and break for labels, so a gap looks like one more dash. A crossing is correct and often cannot be avoided, so a warning would only hide the ones that matter. |
| Rounded bends; arrows meet the body of a person, whose middle counts as the person's middle | Square bends; the whole figure as one rectangle | An arrow used to start in the empty space beside a head, and boxes level with the figure stood above its body. |
| One model, many views; an arrow is lifted to the nearest shown element | One file per diagram | An element is described once, and the levels cannot disagree. A written arrow replaces the lifted ones, so the author keeps the wording. |
| A context view lays out people, scope and the rest in three columns, and an unplaced box keeps its column | One row; or unplaced boxes below everything placed | A context view needs no placement. Placing one box doesn't disturb the others, and a new neighbour causes no overlap. |
| A frozen SVG contract (`docs/svg-contract.md`) | Snapshot tests of whole SVG files | Tests read `data-*` attributes and classes, so renderer styling can change without breaking them. |
| Hand-written SVG writer | An SVG library | The output is small and fully specified, so a library would not save anything. |
| Generated parser committed | Generate at install time | Graders and CI don't need Java. |
| Errors carry element ids in the domain; positions are attached by adapters and the use case | Domain knows source positions | The domain stays free of syntax concerns. `ParsedDiagram.spans` maps ids back to source. |

There is one known visual deviation from the reference. The plan first placed
backend.db with `below backend`, which centers it under Backend. That put it in
the path of the `release -> backend` arrow, which enters Backend's bottom. The
example now places it with `right-of release gap=269`, which matches the
reference, where backend.db sits to the right of that arrow.

## 4. Architecture

### 4.1 Bounded contexts

There are four contexts. Each has its own model, and translators sit at the
boundaries between them.

```mermaid
flowchart LR
    subgraph Language["Language context<br/>(adapters/antlr)"]
        G["Vellum.g4 + generated parser<br/>parse tree with line/col"]
    end
    subgraph Model["Model context, core<br/>(domain/model)"]
        M["C4Model aggregate<br/>Person, SoftwareSystem, Container,<br/>Component, Relationship, View<br/>-> Projection of each view"]
    end
    subgraph Layout["Layout context<br/>(domain/layout)"]
        L["LayoutProblem (sized nodes)<br/>PlacementSolver, OrthogonalRouter<br/>-> Scene"]
    end
    subgraph Rendering["Rendering context<br/>(adapters/svg)"]
        R["SvgSceneRenderer<br/>-> SVG (frozen contract)"]
    end
    G -- "Language→Model translator<br/>ParsedDiagram(model, spans)" --> M
    M -- "Model→Layout translator<br/>(application/translators.py,<br/>owns sizing via TextLayout)" --> L
    L -- "Scene" --> R
```

- **Language → Model.** The parser adapter walks the parse tree and calls the
  aggregate's commands. It returns `ParsedDiagram(model, spans)`, which records
  the source span of every declaration and of every placement line in braces.
- **Model → Layout.** `C4Model.project(view)` says what a view shows. The
  application translator turns that `Projection` into sized `LayoutNode`s. It wraps and measures text through the `TextLayout` port. The
  layout context never measures text and never sees C4 types. Its ids are plain
  strings.
- **Layout → Rendering.** The `Scene` is fully positioned, so the renderer
  makes no decisions.
- Model and layout errors carry element ids only. The use case maps them back to
  line and column through `spans`.

### 4.2 Hexagon

```mermaid
flowchart TB
    subgraph Driving["Driving adapters"]
        CLI["adapters/cli<br/>vellum build / check / serve"]
        WEB["adapters/web<br/>FastAPI playground"]
    end
    subgraph App["Application"]
        UC1["CompileDiagram"]
        UC2["CheckDiagram"]
        TR["translators<br/>(Model→Layout, sizing)"]
        P1(["port: ModelSourceParser"])
        P2(["port: TextLayout"])
        P3(["port: SceneRenderer"])
    end
    subgraph Domain["Domain (stdlib only)"]
        DM["model: C4Model"]
        DL["layout: PlacementSolver,<br/>OrthogonalRouter"]
    end
    subgraph Driven["Driven adapters"]
        ANTLR["adapters/antlr<br/>AntlrModelSourceParser"]
        TEXT["adapters/text<br/>EstimatedTextLayout"]
        SVG["adapters/svg<br/>SvgSceneRenderer"]
    end
    BOOT["bootstrap.py<br/>composition root"]

    CLI --> UC1
    CLI --> UC2
    WEB --> UC1
    UC1 --> TR
    UC2 --> TR
    UC1 --> DL
    TR --> DM
    UC1 -.uses.-> P1 & P2 & P3
    ANTLR -.implements.-> P1
    TEXT -.implements.-> P2
    SVG -.implements.-> P3
    ANTLR --> DM
    BOOT --> CLI & WEB & ANTLR & TEXT & SVG & UC1 & UC2
```

These rules are enforced by import-linter contracts (`make lint-arch`) rather
than by convention:

1. Layers: `vellum.bootstrap` > `vellum.adapters` > `vellum.application` > `vellum.domain`.
2. `vellum.domain` may not import `vellum.application`, `vellum.adapters`, `antlr4`,
   `fastapi`, `starlette` or `uvicorn`.
3. `vellum.domain.model` and `vellum.domain.layout` are independent of each other.
4. `vellum.adapters.svg` may not import `vellum.domain.model`, directly or indirectly.
5. The five adapter packages are independent of each other. The CLI and web
   adapters receive their use cases by injection and never import `bootstrap`.

### 4.3 Domain model

- **Aggregate root `C4Model`.** Its commands are `add_person`, `add_system`,
  `add_container`, `add_component`, `relate`, `define_theme`, `place` and
  `place_inside`. Every rule in
  [`docs/language.md`](language.md) that is not syntax and does not need
  geometry is enforced here.
- **Entities:** `Person`, `SoftwareSystem`, `Container`, `Component`,
  `Relationship`, and `View`, identified by its kind and scope and changed only
  through the root. The root makes the views that its contents call for.
- **Value objects:** `ElementId`, `Name`, `Description`, `Technology`, `Color`,
  `Length`, `Theme`, `Placement` (per axis, `Directional` or `Aligned`), `Side`, `ContainerShape`, `ViewKind`, `ArrowSides`, and
  `Projection`, what one view shows. `Name` and `Description` refuse empty text,
  and `Length` anything outside 0 to 10000.
- **Errors:** `DuplicateElement`, `UnknownElement`, `SystemReference`,
  `SelfRelationship`, `PlacementCycle`, `ConflictingPlacement`, `UnknownTheme`,
  `DuplicateTheme`, `DuplicateRelationship`, `InvalidColor`, `EmptyText`,
  `LengthOutOfRange`, and for views, among others, `WrongScope`, `DuplicateView`,
  `NotInView`, `HiddenInView` and `NoSuchArrow`. The layout context adds `NodeOverlap`,
  `BoundaryOverlap` and `BoundariesOverlap`.

### 4.4 Pipeline

`CompileDiagram.execute(source)` runs these steps:

1. Parse to `ParsedDiagram` (syntax and model errors are raised as `SourceError`).
   Steps 2 to 7 then run once for each view.
2. Project the view and translate it to a `LayoutProblem`, measuring text through
   `TextLayout`.
3. Solve the placements.
4. Compose the scene, shifting it into a 40 px margin.
5. Route the edges and place their labels.
6. Grow the canvas to fit the labels.
7. Render.

`CheckDiagram` runs steps 1 to 6 and skips rendering.

## 5. Test strategy

### 5.1 Seams

Tests are written only at four agreed seams. Internals can then be refactored
freely.

| Seam | Catches | Misses | Tests |
|---|---|---|---|
| `CompileDiagram.execute` / `CheckDiagram.execute` | behavior end to end, asserted on the frozen SVG contract | exact geometry | 208 |
| `C4Model` API | invariants, what each view shows | syntax, geometry | 105 |
| `PlacementSolver.solve` / `OrthogonalRouter.route` | coordinates, route shapes, ports, labels | parsing, rendering | 222 |
| `ModelSourceParser.parse` | grammar acceptance and rejection, line/col, suggestions | layout, rendering | 347 |

Another 34 tests run the command line through the composition root
(`tests/test_bootstrap.py`, `tests/adapters/cli/`), with the real adapters. The web
redesign added 159 tests of the web adapter and 156 of the TypeScript modules
(section 6.5). The counts are from the end of the views run.

Rules that kept the tests honest:

- **Expected values come from hand-worked geometry or from the reference image,
  never from the code's output.** Router and solver tests work out every
  coordinate in a comment above the assertion.
- **Exact numbers only at the layout seam.** At `CompileDiagram`, tests assert
  relations instead: which side an edge attaches to, how many bends it has, that
  ports are distinct and ordered, that a label does not intersect a node, that
  the canvas contains every label. A review found that the first version of
  these tests asserted exact coordinates derived from implementation constants.
  They were rewritten.
- **Fakes behave like the real adapters.** `FixedWidthTextLayout` wraps greedily
  like `EstimatedTextLayout`, but with a fixed 10 px per character. The router's
  label-wrapper fake also wraps to the width it is given, so label tests cover
  blocks whose size depends on the wrap width.
- **The SVG is read through a contract** (`tests/svgquery.py`), not through
  snapshots.

### 5.2 TDD

Work went red, then green, one test at a time. The code was always the minimum
needed to pass, and refactoring was kept out of the loop until the fix phase. A
test that passed on its first run, because a lower seam had already built the
behavior, was committed as `test: ... (already green)` and not counted as a
cycle.

One process gap was found in review. In phases 1 to 4, each test was committed
together with the code that made it pass, so the history does not show the red
step. From phase 5 onward, every cycle is two commits:

1. `test: ... (red)`: the new test, marked `@pytest.mark.xfail(strict=True)`. It
   is recorded failing, and `make test` stays green.
2. `feat: ...`: the code, with the marker removed. Because the marker is
   `strict`, the test suite would fail if the test had started passing before
   the code went in.

Phase 5 has 19 such red commits. The views run (section 6.6) went back to one
commit per green cycle, so its history does not show the red step either. The earlier history cannot be fixed without
rewriting it, so this section records the deviation instead.

### 5.3 MangaHub acceptance

`tests/application/test_mangahub_acceptance.py` compiles `tests/fixtures/mangahub-reference.c4`
twice, once with the estimated text layout and once with the fixed-width fake.
For the containers view it checks facts read off the reference image:

- 2 persons, both left of the boundary, with Reader above Admin
- 1 boundary labelled `MangaHub` and `[Software System]`
- 7 containers inside it, each labelled `[Container: ...]`, with these shapes:
  browser (TUI), terminal (Release CLI, Backend, Catalog), and database (Redis,
  backend.db, catalog.db)
- relative positions: TUI left of Backend, Release below TUI, Backend above
  backend.db, Catalog above catalog.db, Redis and Catalog right of Backend,
  Redis above Catalog
- 8 dashed relationships with arrowheads: tui→backend, release→backend and
  backend→redis have exactly one bend each, and the other five are straight
- tui→backend and backend→redis attach to Backend's top at distinct points
- each label reads as its description followed by `[tech]`

`test_mangahub_views_acceptance.py` does the same for the context view (4 boxes,
3 arrows) and the Backend's components view (9 boxes, 10 arrows, the container
boundary inside the system's). In the context view the reference puts people on
top; Vellum puts them on the left, by choice.

## 6. How the project was built: a multi-agent AI workflow

### 6.1 What humans decided

Before any code was written, the student wrote and approved a plan
(`i-want-to-build-lazy-graham.md`). It fixed:

- the language and its grammar shape (Python and ANTLR, as the course requires;
  relative placement; `//` comments; LL(2))
- the architecture: the bounded contexts and translators, the aggregate and its
  invariants, the ports, and the import-linter contracts
- the four test seams and what each one may assert, the TDD rules, and the
  "(already green)" convention
- the MangaHub acceptance assertions, read off the reference image, and the one
  accepted deviation from it
- the frozen SVG contract
- the git rules: conventional subject-only commits, no AI attribution trailers,
  nothing pushed, and files owned by one agent
- the agent roster and phase order below

The agents implemented that plan. They did not change it. Where an agent needed
something outside its remit, such as a change to a shared file, it reported the
need instead of making the change.

### 6.2 Agents and phases

```mermaid
flowchart LR
    P["Plan<br/>(human-approved)"] --> S["1 · Scaffold agent<br/>repo, contracts, frozen types,<br/>generated parser, slice 1"]
    S --> TM["2 · Model track<br/>C4Model invariants<br/>(worktree)"]
    S --> TR["2 · Router track<br/>OrthogonalRouter<br/>(worktree)"]
    TM --> MA["3 · Main A<br/>slices 2–6"]
    TR --> MA
    MA --> MB["3 · Main B<br/>slices 7–11,<br/>MangaHub green"]
    MB --> PG["4 · Playground<br/>CLI + Flask"]
    MB --> CR["4 · Conformance reviewer<br/>(read-only)"]
    MB --> XR["4 · Correctness reviewer<br/>(read-only)"]
    PG --> F["5 · Fixer + docs<br/>findings, slice 12,<br/>README, report"]
    CR --> F
    XR --> F
```

There were nine agents in five phases, coordinated by a workflow script:

1. **Scaffold.** Set up git, the pinned `pyproject`, the Makefile, the
   import-linter contracts and every package. Froze the geometry, problem and
   scene types, the ports, the DTOs and the aggregate signatures, so that later
   agents could work in parallel against fixed interfaces. Committed the
   generated parser and made slice 1 green.
2. **Two parallel pure-domain tracks.** Each ran in its own git worktree and
   branch, and was merged with `--no-ff`. `pythonpath = ["."]` made each
   worktree test its own code. Each track's first test had to fail, which proved
   that.
3. **Main line, two sequential agents.** Merged the tracks, then built the
   parser, the translators, the solver and the renderer slice by slice, ending
   with MangaHub acceptance green.
4. **Deliver and review, in parallel.**
   - One agent built the CLI and the playground.
   - A read-only conformance reviewer checked contracts, DDD vocabulary, seams,
     tautological tests and TDD history.
   - A read-only correctness reviewer rendered MangaHub and about 60 edge-case sources
     to PNG and compared them with the reference.
5. **Fix and docs.** One agent verified each finding before acting on it, fixed
   the confirmed ones test-first, refactored with the tests green, built slice
   12 (`CheckDiagram`, absolute placement, Z routes) and wrote this report and
   the README.

### 6.3 What the reviews found, and what changed

The two reviewers returned 17 findings. The fixer reproduced each one before
acting on it. The two blockers were crashes: a system used as a relationship
endpoint or a placement target raised a `KeyError` with a traceback, instead of
an error with a line and column. The other confirmed findings were:

- routes forced by hints crossed nodes silently
- labels covered arrowheads on short segments, and became a tower of single
  words on very short ones
- labels overlapped each other
- nodes could be placed on top of each other
- misspelled attribute names and invalid inline colors were accepted silently
- CJK text was never wrapped
- same-side hints drew a route along the node borders
- some errors had no snippet, or pointed past the end of the file
- `gap` had no upper bound

Each got a red test and a fix. The process findings were fixed as well: tests
at `CompileDiagram` that asserted exact coordinates, a weak fake, a dead fake,
split test trees, and the untested composition root.

### 6.4 Observations

- Freezing the shared types in phase 1 is what made the parallel tracks
  possible: both tracks coded against the same frozen types and merged back
  into the main line.
- Read-only reviewers that render images and look at them found real layout
  bugs that the contract-level tests could not see, because those tests assert
  relations, not pixels.
- Agents followed the letter of "commit after green" but merged the red step
  into the same commit. Process rules that should show up in history have to
  say exactly how they should appear there. The strict-xfail red commit is the
  fix this project settled on.

### 6.5 The web redesign

A second run of the same workflow replaced the one-page playground with a
landing page at `/`, the playground at `/playground`, the language reference at
`/docs`, and static 404 and 500 pages. What each page looks like, and why, is
recorded once in [`design.md`](design.md); the chosen mockups are the
acceptance target.

The run added two test seams to the four above: the web adapter through
FastAPI's `TestClient` with the real use case (`tests/adapters/web/`: routes,
tab titles, head tags, navigation, landing examples that are real compiler
output, a docs contents list that equals the headings of `docs/language.md`,
a 500 page that makes no requests), and the pure TypeScript modules in
`web/src/core/` through `node --test` (share-link codec, shortcut table,
playground view state, zoom maths). Layout and colour were checked in a
browser against the mockups at desktop and phone widths, by a visual reviewer
that compared screenshots with the boards. Its findings (button heights,
`gap` highlighted as a keyword, an active-line tint the mockups do not have,
an 8 px divider target) were fixed; the rest are recorded as deviations.

### 6.6 Views

A third run added the context, landscape and component diagrams. The plan was
again written and approved first; the tabs, the landing section and the wording
were picked from mockups while the agents built the rest.

There were nine agents. One refactored to a single implicit view and froze the
new interfaces. Two worked in parallel worktrees, on layout and on the parser.
One merged them and built the views slice by slice, the command line and the
MangaHub example. Then came one for the web pages and one for the documents, two
read-only reviewers, and one that fixed what they found. The layout agent
stopped at a contradiction in the plan (where an unplaced box goes once another
is placed) and the student decided it.

The reviewers returned 16 findings, one of them twice. None was a wrong drawing
of the reference. The ones that led to a fix in the code:

- one drawing written to a directory or a missing folder ended in a traceback
- dense views were slow, because each label was compared with every other one;
  the router now looks only at what is near (44 to 13 seconds for the worst case
  measured, with identical drawings)
- two tabs could have the same label
- the model projected a view whose lines name something it does not draw
- a keyword used as an id got a misleading message when the view was written on
  one line
- MangaHub's card on the landing page opened the playground on another drawing

Rules without a test got one. The findings left open are listed as limitations
or were decisions for the student.

## 7. Limitations

- **Text width is estimated**, not measured from a font. Long labels can come out
  a little wider or narrower than the rendered text.
- **Routing is local.**
  - Each edge is routed on its own. Two edges can still share a segment (for
    example, two Z routes through the same midline). Their labels then compete
    for space, and the second label may overlap the first, with a warning.
  - Routes avoid nodes and do not run along a boundary line, but they do not
    avoid other routes or a boundary's name. An arrow through a name gives no warning, and neither does a label
    that covers another arrow's line.
  - The label candidates are five fixed slots around the midpoint of the
    longest segment. If none of them is clear, the label stays centered and a
    warning is printed.
- **Placement is not optimized.** The solver applies constraints exactly. It
  reports overlaps but doesn't resolve them, except that a gap left out grows to
  clear a boundary. Only a context view has a layout of
  its own. In every other drawing unconstrained elements are laid out left to
  right, so a containers, components or landscape view needs placement to read
  well: without it, arrows cross boxes and labels, with warnings.
- **Four kinds of view.** Context, landscape, container and component diagrams
  exist. There are no deployment, dynamic or code diagrams, no nested systems,
  and no titles, notes or legends in a drawing.
- **Drawings cannot be turned off.** A file always gets a context, containers and
  components drawing for what it has, and no statement leaves a box out of one. The
  containers of two systems are never drawn in one picture.
- **Size is limited.** A file has at most 50 views and draws at most 5,000 arrows
  over all of them, about 240 times the MangaHub example. Routing time grows with
  the arrows drawn, and a compile that has started cannot be stopped.
- **One syntax error per statement.** The parser reports only the first error
  of each broken statement. Model errors are collected across the whole file,
  but only after the syntax is valid.
- **The playground is single-user and local.** The source autosaves to the
  browser's localStorage only, and one file is open at a time. There are no
  accounts. A share link carries the whole source in its fragment, so a large
  diagram makes a long URL; nothing is stored on the server.
