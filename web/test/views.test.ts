// The playground's tabs: which drawings share one, which drawing is open after a
// compile, and what an exported file is called. "Components" is the label the page
// gives the tab that component drawings share.
import { test } from "node:test";
import assert from "node:assert/strict";
import { exportName, openKey, tabLabel, viewTabs, type View } from "../src/core/views.ts";

const view = (key: string, label: string): View => ({ key, label });
const CONTEXT = view("context-mangahub", "Context");
const CONTAINERS = view("containers-mangahub", "Containers");
const BACKEND = view("components-backend", "Backend");
const TUI = view("components-tui", "TUI client");

const labels = (views: View[], open: string): string[] =>
  viewTabs(views, "Components").map((tab) => tabLabel(tab, open));

test("one drawing has no tabs", () => {
  assert.deepEqual(viewTabs([view("diagram", "")], "Components"), []);
  assert.deepEqual(viewTabs([BACKEND], "Components"), []);
  assert.deepEqual(viewTabs([], "Components"), []);
});

test("each drawing has a tab with its own label, in the order of the source", () => {
  const shop = [view("landscape", "Landscape"), view("containers-shop", "Containers - Shop"), view("containers-blog", "Containers - Blog")];
  assert.deepEqual(labels(shop, "landscape"), ["Landscape", "Containers - Shop", "Containers - Blog"]);
});

test("a single component drawing is a plain Components tab, open or not", () => {
  const views = [CONTEXT, CONTAINERS, BACKEND];
  assert.deepEqual(labels(views, CONTEXT.key), ["Context", "Containers", "Components"]);
  assert.deepEqual(labels(views, BACKEND.key), ["Context", "Containers", "Components"]);
  assert.deepEqual(viewTabs(views, "Components").at(-1)?.views, [BACKEND]);
});

test("several component drawings share one tab at the end, wherever the source has them", () => {
  const tabs = viewTabs([BACKEND, CONTEXT, TUI, CONTAINERS], "Components");
  assert.deepEqual(tabs.map((tab) => tab.views), [[CONTEXT], [CONTAINERS], [BACKEND, TUI]]);
});

test("the shared tab reads Components until one is open, then that container's name", () => {
  const views = [CONTEXT, CONTAINERS, BACKEND, TUI];
  assert.deepEqual(labels(views, CONTEXT.key), ["Context", "Containers", "Components"]);
  assert.deepEqual(labels(views, TUI.key), ["Context", "Containers", "TUI client"]);
});

test("the open drawing is kept by its key across compiles", () => {
  assert.equal(openKey([CONTEXT, CONTAINERS, BACKEND], CONTAINERS.key), CONTAINERS.key);
  assert.equal(openKey([BACKEND, CONTAINERS], CONTAINERS.key), CONTAINERS.key);
});

test("without a chosen drawing, or once it is gone, the first tab opens", () => {
  assert.equal(openKey([CONTEXT, CONTAINERS], null), CONTEXT.key);
  assert.equal(openKey([CONTEXT, CONTAINERS], BACKEND.key), CONTEXT.key);
  assert.equal(openKey([BACKEND, CONTEXT], null), CONTEXT.key);
  assert.equal(openKey([BACKEND, TUI], null), BACKEND.key);
  assert.equal(openKey([view("diagram", "")], CONTEXT.key), "diagram");
  assert.equal(openKey([], CONTEXT.key), null);
});

test("an export is named after the file, with the drawing's key when there are several", () => {
  assert.equal(exportName("mangahub.c4", CONTEXT.key, 3), "mangahub-context-mangahub");
  assert.equal(exportName("shop.c4", "diagram", 1), "shop");
  assert.equal(exportName("my.shop.c4", "landscape", 1), "my.shop");
  assert.equal(exportName("", "diagram", 1), "diagram");
});
