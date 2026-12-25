# Vellum design

Status: built (December 2026). This document records what the landing page,
Docs, error pages and playground look like and why. The mockups are the
reference for anything not spelled out here.

## Mockups

Private claude.ai artifacts owned by the project lead; ask them to share access.

- Chosen designs, desktop and phone, one row per page:
  https://claude.ai/artifact/3gbuTcFHn3AieFPXHc8ufP
- Landing page layout research (31 patterns from 20 sites):
  https://claude.ai/artifact/Gc8NazBrP6jikRLvrZiKYa
- Landing page motion research (16 patterns from 24 sites, with recordings):
  https://claude.ai/artifact/JX7z1hmp6xz5XQ2EAC6F8y
- Motion below the hero, between pages and while loading (23 options, each
  recorded on real products): https://claude.ai/artifact/U84btPsecJY3DvABYaM85Q

## Pages

| Page | Route | Tab title |
|---|---|---|
| Landing page | `/` | Vellum |
| Playground | `/playground` | Playground - Vellum |
| Docs (the language reference) | `/docs` (`/language` stays the JSON API) | Docs - Vellum |
| 404 | any unknown path | Page not found - Vellum |
| 500 | server error | Server error - Vellum |

The page name comes first in tab titles so tabs stay apart when cut short.
Separators in UI text are a plain hyphen, never "·".

There is no About page (the landing page describes the project) and no
Licences page or link.

## Look

One look for every page, light only.

Colour:

| Role | Value | Contrast |
|---|---|---|
| Page ground | `#E2EDF8` | |
| Panels and pills | white at 92 % (`#FFFFFFEB`) | |
| Ink (text) | `#10263D` | 12.95 on ground |
| Secondary text | `#2A4058` | 8.97 on ground |
| Muted text | `#4B6580` | 5.10 on ground, 5.99 on a panel |
| Accent (links, strings in code) | `#0A55A8` | 6.15 on ground, 7.30 on white |
| Primary button | `#1F2933` with white text | 14.76 |
| Hover ground | `#E6EAEE` | |
| Danger text on danger tint | `#A3201B` on `#FDECEA` | 6.61 |
| Danger mark (dots, squiggles) | `#C62828` | |
| Warning text on warning tint | `#7A4A00` on `#FFF3D6` | 6.78, 7.48 on white |
| Warning mark (dot, squiggles) | `#B87300` | 3.83 on white |
| Success text ("Copied") | `#1B6B3A` | 6.54 on white |
| Soft glows (hero, closing panel) | `#CFE4FB`, `#D8F1E6`, `#E4DDF8` | decorative |

Code colours, in Docs too: keywords (a view's kind too) and `->` `#10263D` semibold, strings `#0A55A8`, other
values (`red`, `database`, hex, numbers) `#9A3F12`, attribute names `#4B6580`, line numbers `#5E7690` (4.70 on white,
4.65 on a panel), comments `#467062` in italic (5.59 on white, 5.54 on a
panel). The last two replace the mockups' `#93A9C0` (2.42) and `#6A8098`
(4.07), which failed WCAG AA; option C3 on the canvas.

Type: Onest for all UI and prose, Geist Mono for code. Both are on Google
Fonts under the SIL OFL.

Shape: panels are floating white cards with a 16 px radius and the shadow
`0 1px 2px #0A2A4A1F, 0 8px 28px #0A2A4A1A`; navigation and tool groups are
pills (radius 999 px). The drawing itself stays on white, because the C4
colours are chosen for white.

Mascot: Vel, a sheet of tracing vellum with a folded corner and two eyes. It
is the wordmark, the favicon and the character on the landing page, 404 and
empty playground.

Favicon: Vel outlined (white sheet, ink outline, pale blue corner). At 16 px
the corner is dropped. It is `vellum/adapters/web/static/favicon.svg`.

Link preview (`og:image`, 1200 x 630): the landing hero in one image, with
the wordmark, the headline, a drawing and Vel.

Page description (`<meta name="description">` and `og:description`): "Write C4
context, container and component diagrams as text. Vellum sizes the boxes and
routes the arrows." It differs from the headline so a shared link does not
repeat itself.

Navigation, on every page: a white pill with the Vel wordmark (links home),
Playground, Docs and the GitHub mark (icon only, labelled "Vellum on GitHub",
at least 24 px square). "Docs" is used instead of "Language", which most sites
use for a locale switcher.

Licence: MIT. The footer reads "Vellum 0.1.0 - MIT License". Every runtime
dependency is MIT, BSD-3-Clause, PSF-2.0 or SIL OFL 1.1. The licence text is in
`LICENSE`.

## Landing page

Hero: centred headline "Describe your architecture. Vellum draws the
diagram.", with "architecture" cycling through "containers" and "systems";
the subhead "Say what each element is and where it sits. Vellum sizes the
boxes and routes the arrows into C4 context, container and component
diagrams." (LC1); "Open the playground" (primary) and "Read the
docs" (secondary). The cycling word sits in a pill that resizes to each
word: its width eases to the incoming word's width while the words cross-fade.
The hero drawing does not follow the word; it keeps its own 14 s loop. Below it, one panel with the source and its drawing side by
side, and Vel on the panel's corner. The panel plays its typing intro, with a
text cursor blinking at the end of the source once it is typed (still under
reduced motion and without JavaScript), then becomes a live editor (it calls
`/compile`), with its own cursor, as soon as the visitor clicks or types.
The hero editor matches the playground's editor: gutter and divider, fold
chevrons and folding, indent guides inside blocks, active line, selection,
the red line number on an error, matching brackets, completion, templates and
the declaration tooltip; its problems stay in the list under it. The typing
intro and the timeline clips draw their code with the same gutter, divider,
chevrons and guides, so nothing moves when the hero turns live, and the caret
lands where the visitor clicked.

Sections, in order:

1. Hero.
2. One model, every level (LP2): "Declare each element once. Vellum
   draws it at every level: context, containers and components.", then
   the code beside one large drawing, under the playground's tabs: Context,
   Containers and Components. The code is the whole of examples/mangahub.c4,
   the real example, in a panel that scrolls, and it draws exactly the three
   drawings (this replaced LP2c's smaller file). On a phone the code stacks
   above the drawing.
3. A diagram for each scope (FK2): a row for each kind, titled System
   Landscape Diagram, System Context Diagram, Container Diagram and Component Diagram,
   with a line on what each shows. The tabs keep the short names. The drawings are
   all Online shop, so each row zooms further into one example, and each is real compiler output. The words and the drawing
   trade sides from row to row, and stack on a phone. A row opens the playground
   on the drawing it shows. Not chosen: the same four as a list beside one drawing
   (SP2, FK1), four cards (EX2), close-ups (FK3) and cards of different sizes (FK4).
4. What the playground does: a vertical timeline of three looping clips
   (changing a gap moves a box; a misspelt name is underlined and the drawing
   dims; the toolbar's Download opens its menu of Source (.c4), SVG, PNG, Copy
   as PNG and Copy as SVG). The clips mirror the playground, without an Export
   pill. Their text cannot be selected.
5. Closing call to action on a soft glow panel, with Vel.
6. Footer: version and licence, Docs, source link.

Order LO1: the diagrams come before the playground. Removed as repeats: How it
works (the hero shows it), Mistakes in plain words (the clip shows it), the zoom
clip, and Run it on your machine (the commands are in the README). Not chosen:
the same order with How it works kept (LO2). The comparison with Structurizr,
C4-PlantUML and Mermaid (DF0 to DF3) was removed on 22 December 2026.

Motion, CSS with a little JS (landing/motion.ts) for what enters the screen:

- Hero, on a 14 s loop: the source types in line by line, each box appears as
  its statement finishes, then the arrows fade in and their dashes march.
- The headline word changes every 2.5 s; a soft glow drifts behind the hero;
  Vel floats and blinks.
- The header gains a white ground once the page scrolls.
- Under `prefers-reduced-motion: reduce` nothing moves: the finished hero
  shows, only the first headline word appears, and everything below it is in
  place. Without JS everything below the hero is in place too.

Motion below the hero, between pages and while loading (picked and built
22 December 2026):

- S1: the hero panel settles from 96 % to full size over the first 420 px of
  scroll (97 % over 280 px on phones), with no tilt. Scroll-driven CSS, so
  browsers without support show it settled.
- S3: each example drawing plays once when 40 % of it is on screen: the
  boundary, then the boxes 70 ms apart, then the arrows with their labels.
  Until then its parts are hidden, so it never shows finished first.
- S5: rows that scroll sideways (code blocks that overflow) fade at the edge that has more to scroll. This stays
  under reduced motion, since it is a cue, not movement.
- E1: sections fade and rise 20 px once as they enter (560 ms), instead of
  following the scroll.
- E3: items that enter together (the Examples heading and cards) appear 70 ms
  apart.
- E4: the example drawings scale from 92 % to full size as they enter; text
  does not.
- Pages load plainly, with no fade between them (T2 was tried in a demo and
  dropped on 22 December 2026 as feeling slow).
- L2: the playground shows its frame and editor at once and the drawing
  appears when ready, without a fade.
- L5 with L7: while a new drawing renders the old one stays. If the render
  is still running after 400 ms, a 32 px white pill with a turning ring shows
  at the drawing's top right until it ends; fast renders never show it. In
  the playground it is a status region that says "Drawing" only while it
  shows. The landing hero's live editor shows the same pill (it compiles
  through the same loop and server), without the announcement, since that
  drawing is a single image to screen readers. Under reduced motion the ring
  does not turn.
- Skipped: parallax, pinned scrollytelling, blur-in, text wipes, slide-in,
  a page with no motion, a cross-document fade, a client router, a top
  progress bar, a blank page until ready, a centred spinner, skeletons and a
  spinner on every render.

Phones (under 600 px): the header button shortens to "Playground"; the
headline drops to 40 px; buttons go full width; the hero panel and the
timeline clips stack the source above the drawing.

Left out on purpose: About page, comparison with other tools, carousels, logo walls, testimonials, star
counts, benchmarks, an install command in the hero, announcement bars, mega
menus, flickering grids, scrolling logo strips, pulsing dots.

## Docs

Desktop: the nav pill, a contents card on the left (240 px wide) and the page
in a card on the right, 16 px apart. The page heading stays "Language
reference".

Phone: the contents become a row of chips under the nav that scrolls sideways,
with the current section filled in. A table of two columns fits the screen; one
of three keeps its desktop columns and scrolls sideways (WCAG 1.4.10 exempts
data tables).

The page is a reference that starts with a whole example and its drawing, which
the server draws from that example. It has no bulleted lists. The rules of layout,
routing and error reporting are in docs/internals.md, not on the page.

## 404 and 500

Both use the same layout: Vel beside the text on desktop, above it on a phone,
and one button.

- 404: Vel looks lost. "This page doesn't exist", "The link may be old, or the
  address has a typo.", button "Go to the playground". Home is the wordmark.
- 500: Vel is torn and worried. "The server hit an error", "Your source is
  saved in this browser. Reload to try again.", button "Reload". It must be a
  fully static file (inline SVG and CSS, system font fallback, no requests) so
  it renders while the server is failing.

## Playground

Desktop: a top-left pill with the wordmark, Open, "Download ▾", "Examples ▾"
and "?"; the editor in a card on the left; the drawing on the ground to the
right; the zoom pill (−, the Fit icon, +, then Present; no percentage, options Z8 and B0)
at the bottom right. Docs and GitHub
are not on the desktop playground: the wordmark leads home and the Syntax
panel's "Read the full docs" leads to Docs (option N0; mocked and not chosen:
both in the top-left pill, a separate pill at the top right, a More menu).

The drawing refits after each compile until it is zoomed or panned. Then the view
stays put until Fit, another view or another file, or until an edit takes a drawing
that showed as a whole (at least 90 % of its width and height) out of sight: a small
scroll over the drawing must not turn fitting off.

Tabs (W1, WM3, picked 22 December 2026): a file with several views gets a white
pill of tabs centred over the drawing area, 16 px from the top, the open tab
filled with `--primary` like the Code / Drawing toggle. With one drawing there
are no tabs.

- Labels are "Context", "Containers", "Landscape" and "Components", so there are at
  most four tabs, with "Components" last.
- Several diagrams of one kind share its tab, which has a chevron and opens a menu
  of their systems or containers. The tab reads as above while none is open. While
  one is, a context or containers tab adds the system ("Context - Shop"), since both
  can show the same one, and the components tab has the container's name alone
  ("Backend", never "Components: Backend"). Equal names are told apart by their ids.
- Tabs that still don't fit scroll sideways inside the pill, with a fade at the
  edge that has more, and the open tab is scrolled into view.
- A drawing's text cannot be selected on any page, since dragging moves the drawing.
  It stays selectable in a downloaded SVG.
- The tabs are a real tablist with arrow keys. The chosen tab stays open across
  edits; when its view is deleted, the one open before it opens again. Switching fits the drawing.
- An edit that adds one drawing opens it (25 December 2026), as the first container
  does with Containers: the context drawing doesn't show the new box, so the edit
  seemed to do nothing. The context that comes with the first system of a landscape
  doesn't open, since the landscape shows that system too. Several added at once, or another file, open nothing by
  themselves. Not chosen: a tab that follows the cursor, which would switch while the
  reader only looks around the code.

Presenting (FV5, picked 22 December 2026): the Present button leaves only the
drawing, fitted to the whole window, its tabs, and an "Exit" pill at the top
right; Esc exits too. The wheel, pinch and the drawing's keys still zoom and
pan. Without a drawing the button is disabled. Phones don't have it. Mocked and
not chosen: ways to hide only the editor (FV1-FV4, FV6-FV8).

Long lines scroll sideways on desktop, so each statement is one row and the
structure is easy to scan. They wrapped for a short time and that was harder to
read. On phones they wrap, and the rest continues 2 columns in from where the line
starts. Not chosen, since arrows and `tech` run past the pane too: a second string for the description, `desc` in
the braces, text above the element, and separate `desc` statements.

Phone: a top pill with the wordmark, "?" and a More menu (Open; Source (.c4),
SVG, PNG, Copy as PNG, Copy as SVG; MangaHub, Online shop, Clinic; Docs, Vellum on
GitHub; separators between the groups, no headings, no icons). At the bottom, a
Code / Drawing toggle on the left and, in the Drawing view, Fit on the right.
The drawing opens fitted to the screen, upright or sideways; pinch zooms. (MangaHub's containers view fits at
about 22 % upright and 29 % sideways, too small to read descriptions, so
reading detail means pinching in.) With several drawings the tabs are a
full-width row under the top pill, in the Drawing view only (WP1). No zoom
level is shown, with one drawing or several.

States:

- Error: the name is underlined, its line number turns red, and the problem
  list shows the line, column and a suggestion (a problem with no place in
  the source, such as a source over 50 KB, shows no position and its row
  moves no cursor); hovering the underline shows
  the row's own lines, the message and then the suggestion. A note (the
  references to a misspelt declaration, or the declaration a misspelt
  reference is close to) gets the same red wavy underline as an error
  and a tooltip on hover, and nothing else: no row, no count, no
  announcement, no red line number (option D2). Warnings, which
  only a source without errors has, get the same list in amber: a "1 warning" or
  "N warnings" header, rows with their line and column that move the cursor there.
  The same place in the editor has an amber wavy underline, also while the list is
  collapsed, and a tooltip on hover with every warning there. Line numbers stay grey
  and Code gets no dot. The last good drawing stays,
  dimmed. On a phone the list sits above the bottom bar and Code gets a red
  dot. A header row tops the list: a red dot and "1 problem" or "N
  problems", in the danger text colour on the danger tint, and nothing else
  (E2). This one header deliberately breaks the no-counts rule. When the
  problems no longer fit, the list stops at a max height (about three and a
  half rows on a phone, four and a half on a desktop, so a cut row shows it
  scrolls) and scrolls under the pinned header (E3). From two problems the header
  is a button with a chevron that collapses the list to the header alone,
  giving the editor the space (E4, P0); with one problem it is plain, since
  collapsing one row gains nothing. A collapse lasts until the user expands
  the list or the errors are gone; the next errors open it expanded. Collapsed
  warnings also stay so through an error, until a drawing has none. The
  desktop does the same at the foot of the editor card.
- Syntax reference: "?" opens a "Syntax" panel beside the editor, over the
  drawing. It lists each thing as you would type it and in the editor's
  colours (SH2): statements (`person id "Name"`), attributes, placement and
  views. Attributes have a value, or a word for it (`desc="Description"`), and
  are grouped by what takes them (SA2): any element, containers, components, arrows, so `tech` appears three times.
  Structurizr, DBML, Eraser and LikeC4 group theirs the same way. A list of
  choices is muted and indented under the line it belongs to. The title
  is 18 px, section names 15 px and group names 12 px, all semibold ink, so none
  reads as a bold keyword (SC2; not chosen: less space, SC1, and names on a pale
  band, SC3). At 900 px high it scrolls by about 150 px. Not chosen: the whole panel by element kind (SH1), a whole
  example first (SH3), and for attributes a label on each line (SA0, SA1), whole
  lines (SA3) and a grid (SA4). It ends with a "Read the full docs"
  button, which opens a new tab. On a phone it is a sheet from the bottom; the list scrolls and the
  button stays.
- Server unreachable: the drawing is dimmed and a line at the foot of the
  editor reads "Can't reach the server" with "Retry now". On a phone the
  Drawing view shows only the dimmed drawing and a red dot on Code (labelled
  "Can't reach the server" for screen readers); the line is in the Code view.
  The playground also retries on the next edit.
- Empty editor: Vel in the drawing area, "Nothing to draw yet", "Start with a
  person or a container, or load the MangaHub example." and one button, "Load
  the example" (MangaHub). SVG, PNG and the copies are disabled; Source and Share stay enabled. There is no "Open a file" button: Open is
  always in reach, and this state only appears after clearing the source,
  since a first visit loads the example. If the example cannot load because
  the server is down, the server-unreachable line shows instead.

Pasted lines keep their indentation to each other and move together to the block they are
pasted in; pasted right between `{` and `}`, they open it (25 December 2026).

An error on the line being typed waits until the cursor leaves the line, the editor
loses focus or typing pauses for 1.5 s (25 December 2026). Until then the drawing stays
undimmed, since 40% of the steps of typing a correct file are errors. Errors on other
lines show at once, and one already shown stays until its line is right. A warning waits
the same way on that line and the one above, where the next arrow often settles it.

Behaviour kept from the first playground: recompile 300 ms after typing
stops, errors in the text and in a clickable list, the last good drawing kept
while the source has errors, zoom, pan and Fit, SVG and PNG download, open and
save `.c4`, autosave in the browser, and the syntax panel built from
`GET /language`.

Download (X5, replacing Save and the Export pill): a menu of "Source (.c4)"
(the file under the tab's name), a separator, "SVG", "PNG", a separator, "Copy
as PNG" and "Copy as SVG". Without a drawing SVG, PNG and the copies are
disabled; without a clipboard the copies are. With several views the SVG, the PNG
and the copies are of the open tab, and the files are named as the CLI names
them, as in `mangahub-context-mangahub.svg`.

Examples (R2, replacing "Reset to example"): a menu of the landing examples,
MangaHub, Online shop and Clinic, from `GET /example?name=<stem>`. Choosing one replaces
the source and the file name (shop.c4) as one undoable change: Ctrl+Z brings
back both.

Copy as PNG writes `image/png` (works in Chrome, Safari and Firefox; build the
`ClipboardItem` inside the click handler with a `Promise<Blob>` so Safari
accepts it). Copy as SVG writes the markup as text, since `image/svg+xml` on the
clipboard works only in Chrome; add that type as well where
`ClipboardItem.supports` says yes. Do not promise that SVG pastes as an image
into office apps. The copies keep their menu open; on
success the item reads "✓ Copied" in green for two seconds, the same way as
Share.

The editor (the landing hero uses the same editor without the file tab and
status bar, I1 and I2):

- File tab (I1): a strip on top of the editor card with the file's name
  ("mangahub.c4"), no unsaved dot. The name is a button ("Rename
  mangahub.c4"); clicking it turns the stem into a text field, outlined and
  selected, with ".c4" fixed outside the outline in muted text. Enter or
  leaving the field renames, Esc cancels; an empty stem or one with `/ \ : * ?
  " < > |` reverts. The name is what Save and the tab title use. A rename is
  not an edit, so Ctrl+Z leaves it alone.
- Status bar (I2): "Ln 12, Col 18" at the foot of the card, below the
  problems on a desktop (L1) and at the foot of the editor card on a phone; columns in
  characters as the compiler counts them; not a live region.
- Gutter (I3, F1 and F3): line numbers with no tint, a 2 px divider in
  `--divider` 12 px after them, then a fold column with a drawn chevron. With a
  hovering pointer the chevrons show while the pointer is over the gutter; on
  touch they always show; a folded block's chevron always shows. The active
  line is tinted `--subtle` from the divider on. `{ ... }` blocks fold to
  `{ ⋯ }`, and a folded line is tinted from the divider on in `--accent` at
  13 %, about twice the active line's tint. Each block draws a 1 px guide in `--divider` from its
  opening line to its closing one, under the start of its statement; multi-line statements do not fold (the
  boards fold only the system block). Brackets match.
- Indentation: Enter after `{` goes two spaces in, with the closing brace on its
  own line below; elsewhere a new line keeps the indentation above. A `}` typed on
  a blank line lines up with the line that opened its block.
- Completion (A1, A2): plain words, no tags or icons, in the editor's font on a
  white popup that may leave the card; the chosen row is tinted. Statement
  keywords at the start of a line (inside a block, only what it holds), and
  declared ids there too for a relationship; the attributes and placement
  words of the current statement (a deeper-indented line continues the one
  above); an enum's values right after `=` (the only place the list opens
  without a typed prefix); declared ids after a placement word or `->`,
  alphabetically, with the typed prefix emphasised. `view` offers the kinds, then
  the scopes of the right kind; a line in a view offers the declared elements,
  `hide`, the placement words and an arrow's `from` and `to`. Once a file has a
  view, placement and sides are not offered outside one. Ctrl+Space asks. Tab and
  Enter accept, Esc closes, and so does typing a word in full. Every word comes from `GET /language`.
- Templates (A4): Tab right after `person`, `container`, `component` or
  `system` at the start of a line where it may stand inserts `container id "Name"
  shape=box` (the first enum attribute and its first value), `person id "Name"`,
  `component id "Name"` or a system with an empty
  block on its own lines; Tab moves through id, Name and the value. Otherwise
  Tab accepts a completion, indents the selected lines, or adds two spaces at the
  cursor. Shift+Tab takes one level of indentation off the line.
- Declaration tooltip (A3): hovering an element id shows its declaration,
  coloured as in the editor, and "line 15"; Ctrl+K Ctrl+I shows it for the id
  at the cursor. Not on touch, where a tap would leave it over the completion
  list.

Keyboard shortcuts (Mac uses Cmd where this says Ctrl):

| Action | Keys | Works |
|---|---|---|
| Open `.c4` | Ctrl+O | everywhere, overrides the browser |
| Download the source `.c4` | Ctrl+S | everywhere, overrides the browser |
| Download menu | Ctrl+Shift+E | everywhere |
| Copy PNG | Shift+Alt+C | everywhere |
| Zoom in, out | `=`, `-` (also Ctrl+=, Ctrl+-) | drawing focused |
| Zoom to 100 % | Shift+0 | drawing focused |
| Fit | Shift+1 | drawing focused |
| Pan | arrow keys (Shift for bigger steps) | drawing focused |
| Syntax panel | `?` with the drawing focused; Ctrl+Shift+/ anywhere | |
| Close a panel | Esc | panel focused |
| Stop presenting | Esc | while presenting |
| Comment out, uncomment the selected lines (a folded block whole) | Ctrl+/ | editor focused |
| Split a comment, whose rest stays one (at its end, a plain new line) | Enter | cursor inside a comment |
| Fold, unfold a block | Ctrl+Shift+[ and ] (Mac: Cmd+Alt+[ and ]) | editor focused |
| Fold all, unfold all | Ctrl+Alt+[ and ] | editor focused |
| Declaration of the id at the cursor | Ctrl+K Ctrl+I | editor focused |

Single-key shortcuts work only while the drawing has focus, which meets WCAG
2.1.4, so the drawing must be focusable (`tabindex="0"`). Avoid Ctrl+/ and
Ctrl+Shift+K, which the code editor uses for comment and delete line. These
follow Excalidraw, tldraw, Figma and draw.io; Ctrl+Shift+E in Edge was not
checked.

New: a shareable link. A quiet "Share" button with a share icon (a box with
an arrow) sits at the right end of the editor's file tab strip (H4), on phones
too. It copies a URL with the
source compressed into it, and with several views the open tab (`&v=` and the
drawing's key); opening the link loads that source, with no server storage. Links
without a tab open the first. After a click the button reads "✓ Copied" in green (`#1B6B3A`,
6.54:1 on white) for two seconds, announced through a polite live region. On a
phone, it stays in the tab strip of the Code view. Mocked and not chosen: Share in the top
pill, "Copy link" in the Export menu, an icon-only button; for the feedback, a
toast above the button, a tooltip, and a toast at the bottom centre.

## Accessibility

Requirements, by WCAG 2.2 criterion:

- 1.4.3: text at 4.5:1 at least, including muted labels and code colours
  (two code colours above were changed for this).
- 1.4.11: control borders, focus rings and icons at 3:1 at least.
- 1.4.1: error, offline and pressed states carry a word or a shape as well as
  colour; the red dot on Code has a text label.
- 2.4.7 and 2.4.11: every focusable element shows a focus ring (use `outline`
  so it survives forced-colours mode), and no panel hides a focused control.
- 2.5.8: pointer targets at least 24 by 24 px.
- 2.1.1 and 2.1.4: everything works by keyboard, including zoom, pan and Fit;
  single-key shortcuts work only while the drawing has focus.
- Motion: nothing moves under `prefers-reduced-motion: reduce`.
- Live regions: the status and the problem list stay polite live regions;
  announce changes in the count of errors or warnings, not every recompile.

## Research summary

Playground (7 tools tried on 20 December 2026: Mermaid Live Editor, D2
Playground, Structurizr playground, PlantUML server, Graphviz Online,
Excalidraw, IcePanel docs). Vellum already beats most of them where it counts:
live recompile, every error listed, plain-language messages, and a drawing
that stays on screen while you fix a typo. Avoid errors shown only on hover
(D2), banners that replace the drawing (Structurizr) and errors drawn into the
image (PlantUML).

Landing pages (21 studied on 20 December 2026). The strongest pages show code
beside its result in the first screen (Mermaid docs, tldraw, Structurizr),
commit to one visual idea, and change layout when the content changes kind.
Common clutter is announcement bars, logo walls, cookie banners over the
product and repeated "Learn more" links.

Motion (24 pages recorded on 20 December 2026). Liked and used: a demo that
plays itself, a diagram that draws itself, a changing headline word, a soft
moving glow, a floating mascot, sections that rise into view, looping clips
and a header that reacts to scrolling. Skipped: flickering grids, logo strips,
animated numbers and pulsing dots. Sites differ widely in honouring reduced
motion (IcePanel and Bun stop almost everything; Typst and D2 do not react).

UI framework (checked 21 December 2026): none. No comparable diagram-text
playground uses one: D2 Playground, Graphviz Online and the PlantUML server
are plain JavaScript or TypeScript around an imperatively mounted editor (their
repositories declare no React, Vue, Svelte, Angular, Preact, Solid or Lit); the
Structurizr playground's source is not public and was not checked. React appears only in
canvas apps (Excalidraw, tldraw) and in docs sites built on Docusaurus or
Next.js, and even there the code editor is mounted imperatively. Revisit only
if drag-to-edit is added.

Error reporting (checked 22 December 2026): one syntax error per broken
statement, with recovery at the next statement; names and layout are checked
only once the syntax is clean. The Go compiler reports at most one error per
line and skips to a stop set of statement keywords; TypeScript recovers inside
lists at the next element that can start one; Elm stops at the first phase that
fails; ANTLR's DefaultErrorStrategy resynchronises on the follow set, which
lands mid-statement and cascades, so Vellum's parser skips to the next line
that starts a statement instead.

Files with no view (checked and picked 25 December 2026): people draw from the top
down, and the first container used to turn their arrows to the system into errors and
freeze the drawing. Picked: always make the views, as Structurizr does with a landscape,
a context and a containers view for each system
([defaults](https://docs.structurizr.com/dsl/defaults)). LikeC4 makes a
[landscape](https://likec4.dev/dsl/views/). D2 and Mermaid flowcharts keep one drawing
and join the arrow to the outer box. No tool that could be checked rejects the arrow.
Not picked: making views only when an arrow joins a system with containers (the tabs
would vanish when that arrow moves to a container), a button that writes the views into
the file, and arrows that end on the outline. A written view replaces only the made one
of the same drawing, so that placing one component does not close the other tabs; not
picked: any written view turning the made ones off. IcePanel, Ilograph, Eraser and
C4-PlantUML were read about, not run.

Groups (25 December 2026): a group makes the landscape, and placement in its braces is for
that drawing (docs/adr/0002-a-group-makes-the-landscape.md).

Order of drawing (25 December 2026): one box at a time, add it, connect it, and place it only
when it belongs elsewhere than in the row, since `right-of web` beside `web -> api` says the
same twice. Opening a box up adds arrows and changes none, as in `mangahub.c4`: each drawing
gets its own words. Not picked: moving the wide arrow to the inner box, which saves a line but
sends the author back to finished ones.
Writing all arrows first and the layout after was tried in the docs and dropped, since
nobody works that way. Arrows may stand in the braces of a system, container or group;
[Structurizr](https://docs.structurizr.com/dsl/language) allows them in the first two. A
box, its place and its arrow are then together, and placement in a view is for the drawing
that needs more. Tools that place on the element (TikZ, Pikchr) make a single drawing. Not
picked: a direction on the arrow, as C4-PlantUML has, since one arrow is drawn in several
views and a direction that suits one can be wrong in another. Open: an automatic containers
layout that follows the arrows instead of one row.

Phone tables (6 sites checked at 390 px): Figma puts the row name above the
columns; Linear, Supabase and Warp show one column at a time; Stripe uses
cards; Raycast scrolls sideways.

## Sources

- Playground tools: https://mermaid.live/edit, https://play.d2lang.com,
  https://playground.structurizr.com, https://www.plantuml.com/plantuml/uml/,
  https://dreampuf.github.io/GraphvizOnline/, https://excalidraw.com,
  https://docs.icepanel.io/core-features/diagramming.md
- Landing pages: https://mermaid.js.org/, https://mermaid.ai/,
  https://d2lang.com/, https://structurizr.com/, https://plantuml.com/,
  https://icepanel.io/, https://www.eraser.io/, https://linear.app/,
  https://vercel.com/, https://www.raycast.com/, https://www.warp.dev/,
  https://supabase.com/, https://resend.com/, https://plus.excalidraw.com/,
  https://tldraw.dev/, https://www.figma.com/, https://whimsical.com/,
  https://astro.build/, https://bun.sh/, https://biomejs.dev/,
  https://deno.com/
- Also recorded for motion: https://zed.dev/, https://gleam.run/,
  https://typst.app/, https://stripe.com/, https://www.framer.com/,
  https://clerk.com/, https://mintlify.com/
- Copy and shortcuts: https://developer.mozilla.org/en-US/docs/Web/API/ClipboardItem,
  https://www.w3.org/WAI/WCAG21/Understanding/character-key-shortcuts,
  https://github.com/excalidraw/excalidraw, https://github.com/tldraw/tldraw,
  https://github.com/jgraph/drawio, https://github.com/codemirror/commands
- UI framework: https://github.com/terrastruct/d2-playground,
  https://github.com/dreampuf/GraphvizOnline,
  https://github.com/plantuml/plantuml-server
- Error reporting: https://github.com/golang/go/blob/master/src/cmd/compile/internal/syntax/parser.go,
  https://github.com/microsoft/TypeScript/blob/main/tsc/internal/parser/parser.go,
  https://github.com/elm/compiler/blob/master/compiler/src/Compile.hs,
  https://github.com/antlr/antlr4/blob/dev/runtime/Python3/src/antlr4/error/ErrorStrategy.py
- WCAG 2.2: https://www.w3.org/TR/WCAG22/
- Contrast ratios use the WCAG 2 relative-luminance formula; panel ratios
  assume white at 92 % over the page ground.
