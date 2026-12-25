// Pasted lines line up with where they are pasted.
import { test } from "node:test";
import assert from "node:assert/strict";
import { reindent } from "../src/core/pasteindent.ts";

const BOXES = '  container a "A"\n  container b "B" {\n    component c "C"\n  }\n  container d "D"\n';

test("a block copied with its indentation lands level", () => {
  const level = 'container a "A"\n  container b "B" {\n    component c "C"\n  }\n  container d "D"\n';
  assert.equal(reindent(BOXES, 2), level);
});

test("a copy that starts after the first line's indentation lands the same", () => {
  assert.equal(reindent(BOXES.trimStart(), 2), reindent(BOXES, 2));
});

test("deeper and shallower targets move every line", () => {
  assert.equal(reindent('  a -> b "x"\n  b -> c "y"', 4), 'a -> b "x"\n    b -> c "y"');
  assert.equal(reindent('  a -> b "x"\n  b -> c "y"', 0), 'a -> b "x"\nb -> c "y"');
});

test("a block's inside stays deeper than its first line, closed or not", () => {
  assert.equal(reindent('system s "S" {\n  container a "A"\n}', 0), 'system s "S" {\n  container a "A"\n}');
  assert.equal(reindent('system s "S" {\n  container a "A"', 0), 'system s "S" {\n  container a "A"');
  assert.equal(reindent('container b "B" {\n    component c "C"\n  }', 2), 'container b "B" {\n    component c "C"\n  }');
  assert.equal(reindent('container b "B" {\n  }\n  container d "D"', 2), 'container b "B" {\n  }\n  container d "D"');
});

test("lines that go on from the one above keep their extra indentation", () => {
  const text = '  container a "A"\n      desc="x"\n  container b "B"';
  assert.equal(reindent(text, 2), 'container a "A"\n      desc="x"\n  container b "B"');
  assert.equal(reindent(text.trimStart(), 2), reindent(text, 2));
});

test("one line loses its leading space, blank lines stay empty and tabs become spaces", () => {
  assert.equal(reindent('    a -> b "x"', 2), 'a -> b "x"');
  assert.equal(reindent('  a "A"\n   \n  b "B"', 4), 'a "A"\n\n    b "B"');
  assert.equal(reindent('\tcontainer a "A" {\n\t\tcomponent c "C"\n\t}', 2), 'container a "A" {\n    component c "C"\n  }');
});
