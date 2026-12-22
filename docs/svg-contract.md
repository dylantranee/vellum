# Frozen SVG contract

Tests read rendered SVG only through the elements and attributes below
(`tests/svgquery.py` implements the reader). Renderers may add anything else,
but must not change or remove these. All coordinates are diagram units (px),
origin top-left, written as plain numbers.

## Document

```xml
<svg xmlns="http://www.w3.org/2000/svg" class="vellum-diagram"
     width="W" height="H" viewBox="0 0 W H">
  <defs>
    <marker id="vellum-arrow" ...>...</marker>   <!-- open chevron -->
  </defs>
  ...boundaries, then edges, then nodes, then labels...
</svg>
```

## Nodes (persons, systems, containers and components)

```xml
<g class="vellum-node" data-id="ID" data-kind="KIND" data-shape="SHAPE"
   data-x="X" data-y="Y" data-w="W" data-h="H">
  ...shape drawing...
  <text>
    <tspan class="vellum-name">Name</tspan>
    <tspan class="vellum-meta">[Person]</tspan>          <!-- or one of the type lines below -->
    <tspan class="vellum-desc">first description line</tspan>
    <tspan class="vellum-desc">next line</tspan>
  </text>
</g>
```

- `data-kind`: `person` | `system` | `container` | `component`.
- `data-shape`: `person` | `box` | `terminal` | `browser` | `database` | `component`.
  A system is a `box`; a component is always shape `component`, a box with two
  small bars across its left edge that `data-x` and `data-w` do not count.
- The type line is `[Person]`, `[Software System]`, `[Software System, External]`,
  `[Container]`, `[Container: tech]`, `[Component]` or `[Component: tech]`.
- `data-x`, `data-y`, `data-w`, `data-h`: the node's bounding rect (for a
  person this includes the head).
- Each wrapped line is one `<tspan>`; a role class is one of `vellum-name`,
  `vellum-meta`, `vellum-desc`.

## Boundaries (software systems, and the container of a components view)

```xml
<g class="vellum-boundary" data-id="ID" data-kind="system"
   data-x="X" data-y="Y" data-w="W" data-h="H">
  <rect .../>
  <text>
    <tspan class="vellum-name">MangaHub</tspan>
    <tspan class="vellum-meta">[Software System]</tspan>
  </text>
</g>
```

- `data-kind`: `system` | `container`; a container's type line is `[Container: tech]`
  or `[Container]`.
- A nested boundary comes after the one around it.

The label sits at the bottom-left inside the boundary.

## Edges (relationships)

```xml
<path class="vellum-edge" data-from="SRC" data-to="DST" data-bends="N"
      d="M x0 y0 L x1 y1 ..." stroke-dasharray="..." marker-end="url(#vellum-arrow)"/>
```

- `d` uses only absolute `M` and `L` commands; the first point is on the
  source border and the last on the target border.
- `data-bends` = number of points in `d` minus 2.
- Every edge is dashed and has `marker-end="url(#vellum-arrow)"`.

## Edge labels

```xml
<g class="vellum-label" data-edge="SRC->DST">
  <rect .../>   <!-- white background -->
  <text>
    <tspan class="vellum-label">Calls the API and receives</tspan>
    <tspan class="vellum-label">[HTTP :8080]</tspan>
  </text>
</g>
```

- `data-edge` is `SRC->DST`; if the same pair occurs again, the second gets
  `SRC->DST#2`, the third `#3`, and so on.
- The tspan texts joined by single spaces equal the description, a space, and
  `[tech]` (or just the description when there is no technology).

## Styling (fixed; themes change only the element color)

- Nodes and boundaries: white fill; stroke and text in the element color.
- Edges: dark grey (#444444) dashed stroke, open chevron arrowhead.
- Labels: dark grey (#444444) text on a white rect.
- Font stack: `Inter, Helvetica, Arial, sans-serif`.
