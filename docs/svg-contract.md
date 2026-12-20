# Frozen SVG contract

Tests read rendered SVG only through the elements and attributes below
(`tests/svgquery.py` implements the reader). Renderers may add anything else,
but must not change or remove these. All coordinates are diagram units (px),
origin top-left, written as plain numbers.

## Document

```xml
<svg xmlns="http://www.w3.org/2000/svg" class="vd-diagram"
     width="W" height="H" viewBox="0 0 W H">
  <defs>
    <marker id="vd-arrow" ...>...</marker>   <!-- open chevron -->
  </defs>
  ...boundaries, then edges, then nodes, then labels...
</svg>
```

## Nodes (persons and containers)

```xml
<g class="vd-node" data-id="ID" data-kind="KIND" data-shape="SHAPE"
   data-x="X" data-y="Y" data-w="W" data-h="H">
  ...shape drawing...
  <text>
    <tspan class="vd-name">Name</tspan>
    <tspan class="vd-meta">[Person]</tspan>          <!-- or [Container: tech] / [Container] -->
    <tspan class="vd-desc">first description line</tspan>
    <tspan class="vd-desc">next line</tspan>
  </text>
</g>
```

- `data-kind`: `person` | `container`.
- `data-shape`: `person` | `box` | `terminal` | `browser` | `database`.
- `data-x`, `data-y`, `data-w`, `data-h`: the node's bounding rect (for a
  person this includes the head).
- Each wrapped line is one `<tspan>`; a role class is one of `vd-name`,
  `vd-meta`, `vd-desc`.

## Boundaries (software systems)

```xml
<g class="vd-boundary" data-id="ID" data-kind="system"
   data-x="X" data-y="Y" data-w="W" data-h="H">
  <rect .../>
  <text>
    <tspan class="vd-name">MangaHub</tspan>
    <tspan class="vd-meta">[Software System]</tspan>
  </text>
</g>
```

The label sits at the bottom-left inside the boundary.

## Edges (relationships)

```xml
<path class="vd-edge" data-from="SRC" data-to="DST" data-bends="N"
      d="M x0 y0 L x1 y1 ..." stroke-dasharray="..." marker-end="url(#vd-arrow)"/>
```

- `d` uses only absolute `M` and `L` commands; the first point is on the
  source border and the last on the target border.
- `data-bends` = number of points in `d` minus 2.
- Every edge is dashed and has `marker-end="url(#vd-arrow)"`.

## Edge labels

```xml
<g class="vd-label" data-edge="SRC->DST">
  <rect .../>   <!-- white background -->
  <text>
    <tspan class="vd-label">Calls the API and receives</tspan>
    <tspan class="vd-label">[HTTP :8080]</tspan>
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
