# 5. A container stands in a system

Status: accepted, 27 December 2026

## Context

A container could be declared at the top of a file, outside every system, while a
component had to be inside a container. The form dates from before `system` had braces.
No example and no fixture used it. In C4 a container is part of a software system, and a
container outside one needed its own rule in the landscape and in the context.

## Decision

`container` is written only in the braces of a system, as `component` is written only in
the braces of a container. A container at the top of a file is one error, `a container
goes inside a system`, and each such container gets its own. The containers of a system
whose opening line is broken add no errors.

The model still accepts a container without a system, since nothing in the language can
make one.

## Consequences

- Files and shared links with a container at the top no longer compile until it is moved
  into a system.
- A sketch of a few boxes uses `system` for them, or one system around its containers.
- The landscape and the context show people and systems only.
- A file with a container always has a containers drawing, so it has more than one
  drawing.
- The editor offers `container` only inside a system.

Not chosen: drawing a container at the top as a system, since the file would then say one
thing and the drawing another.
