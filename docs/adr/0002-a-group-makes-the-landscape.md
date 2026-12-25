# 2. A group makes the landscape

Status: accepted, 25 December 2026

## Context

A system with containers gets a containers drawing, a container with components gets a
components drawing, and a placement line in their braces is for that drawing. A group
had neither: it was drawn only after `view landscape` was written, and its boxes were
arranged in that view, away from where they are declared. Writing a landscape therefore
felt like another language than writing the rest.

## Decision

- A group with a person or a system in it makes the landscape.
- A placement line in the braces of a group is for the landscape. It may name boxes
  outside the group, as a container's lines may name boxes outside the container.
- When there is a landscape, the context that Vellum makes shows only what its system is
  joined to. Without one it still shows everything, so that nothing typed goes missing.

## Consequences

- No example needs a `view`. It stays for a landscape without a group, a context of
  another system, `hide`, and what holds in one drawing only.
- A file with a group and no `view landscape` gets one more drawing, and its context may
  show fewer boxes.
- All groups share one landscape, so two of them cannot place the same box on one axis.

Not chosen: placing the boxes on their declarations, since that also rearranges the
context.
