// The playground's tabs: which drawings share one, which drawing is open after a
// compile, and what an exported file is called. "Components" is the label the page
// gives the tab of component drawings.
import { test } from "node:test";
import assert from "node:assert/strict";
import { addedKey, exportName, menuLabel, openKey, tabLabel, viewTabs, type View } from "../src/core/views.ts";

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

test("each kind has a tab, in the order of the source", () => {
  const views = [CONTAINERS, view("landscape", "Landscape"), CONTEXT];
  assert.deepEqual(labels(views, "landscape"), ["Containers", "Landscape", "Context"]);
});

const SHOP = view("context-shop", "Context - Shop");
const PAY = view("context-pay", "Context - Payments");
const SHOP_PARTS = view("containers-shop", "Containers - Shop");
const PAY_PARTS = view("containers-pay", "Containers - Payments");

test("several context or containers drawings share one tab, where the first of them is", () => {
  const tabs = viewTabs([SHOP, SHOP_PARTS, view("landscape", "Landscape"), PAY, PAY_PARTS], "Components");
  assert.deepEqual(tabs.map((tab) => tab.views.map((v) => v.key)), [
    ["context-shop", "context-pay"],
    ["containers-shop", "containers-pay"],
    ["landscape"],
  ]);
});

test("their tab keeps the kind while one is open, and its menu leaves the kind out", () => {
  const views = [SHOP, PAY, SHOP_PARTS, PAY_PARTS];
  assert.deepEqual(labels(views, PAY.key), ["Context - Payments", "Containers"]);
  assert.deepEqual(labels(views, SHOP_PARTS.key), ["Context", "Containers - Shop"]);
  const [context] = viewTabs(views, "Components");
  assert.deepEqual(context.views.map((v) => menuLabel(context, v)), ["Shop", "Payments"]);
});

test("a system's name may hold the separator", () => {
  const views = [view("context-a", "Context - Shop - EU"), view("context-b", "Context - Shop - US")];
  const [tab] = viewTabs(views, "Components");
  assert.equal(tab.label, "Context");
  assert.deepEqual(tab.views.map((v) => menuLabel(tab, v)), ["Shop - EU", "Shop - US"]);
});

test("the menu of the components tab has their labels as they are", () => {
  const named = view("components-x", "Components - X");
  const [tab] = viewTabs([BACKEND, named], "Components");
  assert.deepEqual(tab.views.map((v) => menuLabel(tab, v)), ["Backend", "Components - X"]);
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
  assert.equal(openKey([CONTEXT, CONTAINERS, BACKEND], [CONTAINERS.key]), CONTAINERS.key);
  assert.equal(openKey([BACKEND, CONTAINERS], [CONTAINERS.key]), CONTAINERS.key);
});

test("without a chosen drawing, or once it is gone, the first tab opens", () => {
  assert.equal(openKey([CONTEXT, CONTAINERS], []), CONTEXT.key);
  assert.equal(openKey([CONTEXT, CONTAINERS], [BACKEND.key]), CONTEXT.key);
  assert.equal(openKey([BACKEND, CONTEXT], []), CONTEXT.key);
  assert.equal(openKey([BACKEND, TUI], []), BACKEND.key);
  assert.equal(openKey([view("diagram", "")], [CONTEXT.key]), "diagram");
  assert.equal(openKey([], [CONTEXT.key]), null);
});

test("when the open drawing is gone, the one open before it opens again", () => {
  assert.equal(openKey([CONTEXT, CONTAINERS], [BACKEND.key, CONTAINERS.key, CONTEXT.key]), CONTAINERS.key);
  assert.equal(openKey([CONTEXT, CONTAINERS], [BACKEND.key, TUI.key, CONTEXT.key]), CONTEXT.key);
});

const ONLY = view("diagram", "");
const LANDSCAPE = view("landscape", "Landscape");

test("an edit that adds one drawing says which", () => {
  assert.equal(addedKey([CONTEXT, CONTAINERS], [CONTEXT, CONTAINERS, BACKEND]), BACKEND.key);
  assert.equal(addedKey([CONTEXT, CONTAINERS, BACKEND], [CONTEXT, CONTAINERS, TUI, BACKEND]), TUI.key);
});

test("the only drawing of a file is the context, or the landscape, once there are more", () => {
  assert.equal(addedKey([ONLY], [CONTEXT, CONTAINERS]), CONTAINERS.key);
  assert.equal(addedKey([ONLY], [LANDSCAPE, CONTEXT]), LANDSCAPE.key);
  assert.equal(addedKey([ONLY], [LANDSCAPE, BACKEND]), BACKEND.key);
});

test("the context that comes with the first system of a landscape does not count as added", () => {
  assert.equal(addedKey([LANDSCAPE], [LANDSCAPE, CONTEXT]), null);
  assert.equal(addedKey([LANDSCAPE, CONTEXT], [LANDSCAPE, CONTEXT, CONTAINERS]), CONTAINERS.key);
  assert.equal(addedKey([LANDSCAPE, SHOP], [LANDSCAPE, SHOP, PAY]), PAY.key);
});

test("no drawing counts as added by a first compile, several at once, none, a removal or a rename", () => {
  assert.equal(addedKey([], [CONTEXT]), null);
  assert.equal(addedKey([ONLY], [CONTEXT, CONTAINERS, BACKEND]), null);
  assert.equal(addedKey([ONLY], [ONLY]), null);
  assert.equal(addedKey([CONTEXT, CONTAINERS], [CONTEXT, CONTAINERS]), null);
  assert.equal(addedKey([CONTEXT, CONTAINERS], [ONLY]), null);
  assert.equal(addedKey([CONTEXT, BACKEND], [CONTEXT, TUI]), null);
});

test("an export is named after the file, with the drawing's key when there are several", () => {
  assert.equal(exportName("mangahub.c4", CONTEXT.key, 3), "mangahub-context-mangahub");
  assert.equal(exportName("shop.c4", "diagram", 1), "shop");
  assert.equal(exportName("my.shop.c4", "landscape", 1), "my.shop");
  assert.equal(exportName("", "diagram", 1), "diagram");
});
