import "../shared/base.css";
import "../shared/code.css";
import "../shared/editor.css";
import "../shared/tabs.css";
import "./style.css";
import { tokenSpans } from "../shared/highlight.ts";
import { byId, required } from "../shared/dom.ts";
import { typingSchedule } from "./typing.ts";
import { carrySources } from "./carry.ts";
import { dressSheet } from "./sheet.ts";
import { startMotion } from "./motion.ts";
import { moveWithKeys, selectTab } from "../shared/tablist.ts";

const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
const WORD_MS = 2500;

function watchScroll(header: HTMLElement): void {
  const update = (): void => {
    header.classList.toggle("is-scrolled", window.scrollY > 0);
  };
  window.addEventListener("scroll", update, { passive: true });
  update();
}

// Headline word: the pill takes each word's own width while the words cross-fade.
// Widths are measured once the fonts are in, and again when the layout changes.
function cycleWords(pill: HTMLElement): void {
  const words = [...pill.querySelectorAll<HTMLElement>(".word")];
  let widths: number[] = [];
  let current = 0;
  let timer: ReturnType<typeof setInterval> | undefined;

  const measure = (): void => {
    widths = words.map((w) => w.getBoundingClientRect().width);
    if (pill.classList.contains("is-sized")) pill.style.width = `${widths[current]}px`;
  };

  const show = (next: number): void => {
    words[current].classList.remove("is-current");
    words[current].classList.add("is-leaving");
    words[next].classList.remove("is-leaving");
    words[next].classList.add("is-current");
    current = next;
    pill.style.width = `${widths[current]}px`;
  };

  const start = (): void => {
    if (reducedMotion.matches) return;
    measure();
    current = 0;
    words.forEach((w, i) => w.classList.toggle("is-current", i === 0));
    pill.style.width = `${widths[0]}px`;
    pill.classList.add("is-sized");
    timer = setInterval(() => show((current + 1) % words.length), WORD_MS);
  };

  const stop = (): void => {
    clearInterval(timer);
    pill.classList.remove("is-sized");
    pill.style.width = "";
    words.forEach((w) => w.classList.remove("is-current", "is-leaving"));
  };

  void document.fonts.ready.then(() => {
    start();
    new ResizeObserver(measure).observe(pill.parentElement ?? pill);
  });
  reducedMotion.addEventListener("change", () => (reducedMotion.matches ? stop() : (stop(), start())));
}

function highlight(texts: HTMLElement[], source: string): void {
  const spans = tokenSpans(source);
  let offset = 0;
  for (const line of texts) {
    const text = line.textContent ?? "";
    const end = offset + text.length;
    const parts: (string | HTMLElement)[] = [];
    let at = offset;
    for (const [from, to, cls] of spans) {
      if (to <= offset || from >= end) continue;
      const a = Math.max(from, offset);
      const b = Math.min(to, end);
      if (a > at) parts.push(source.slice(at, a));
      const span = document.createElement("span");
      span.className = cls;
      span.textContent = source.slice(a, b);
      parts.push(span);
      at = b;
    }
    if (at < end) parts.push(source.slice(at, end));
    const cursor = line.querySelector(".hero-cursor");
    line.replaceChildren(...parts, ...(cursor ? [cursor] : []));
    offset = end + 1;
  }
}

function scheduleTyping(panel: HTMLElement, lines: HTMLElement[], drawing: HTMLElement, source: string): void {
  const plan = typingSchedule(source);
  const last = plan.lines.at(-1) ?? 0;
  lines.forEach((line, i) => line.style.setProperty("--d", `${plan.lines[i] ?? last}s`));
  const delay = (el: Element, seconds: number | undefined): void => {
    if (seconds !== undefined) (el as HTMLElement | SVGElement).style.setProperty("--d", `${seconds}s`);
  };
  for (const el of drawing.querySelectorAll("[data-id]")) delay(el, plan.elements[el.getAttribute("data-id") ?? ""]);
  for (const el of drawing.querySelectorAll("path.vellum-edge")) {
    delay(el, plan.edges[`${el.getAttribute("data-from")}->${el.getAttribute("data-to")}`]);
  }
  for (const el of drawing.querySelectorAll("[data-edge]")) {
    delay(el, plan.edges[(el.getAttribute("data-edge") ?? "").replace(/#\d+$/, "")]);
  }
  if (!reducedMotion.matches) panel.classList.add("is-typing");
}

// The live editor replaces the typing intro on the first click, tap or focus. It
// draws the same rows, so the caret goes where the click was, or where the
// typing intro's cursor stood.
async function goLive(
  panel: HTMLElement,
  pre: HTMLElement,
  drawing: HTMLElement,
  source: string,
  at: { x: number; y: number } | null,
): Promise<() => string> {
  // The editor adds its fold column once the language reference is in; having it
  // already lets that happen before the first paint, so the code doesn't shift.
  const [{ createEditor }, { createCompileLoop }, { createRenderMark }] = await Promise.all([
    import("../shared/editor.ts"),
    import("../shared/compile.ts"),
    import("../shared/rendermark.ts"),
    import("../shared/api.ts").then(({ fetchLanguage }) => fetchLanguage().catch(() => undefined)),
  ]);
  panel.classList.remove("is-typing");
  // Take focus only if the visitor is still on the source: a Tab that went past it
  // while the editor loaded must not be pulled back.
  const keepFocus = document.activeElement === pre || document.activeElement === document.body;
  const host = document.createElement("div");
  host.className = "hero-live";
  pre.replaceWith(host);
  let loop: { schedule(): void } | undefined;
  const view = createEditor(host, {
    doc: source,
    label: "Diagram source",
    lineWord: pre.dataset.lineWord ?? "",
    lineWrapping: window.matchMedia("(max-width: 599px), (max-height: 499px)").matches,
    onChange: () => loop?.schedule(),
  });
  loop = createCompileLoop({
    view,
    problems: byId("hero-problems"),
    sheet: drawing,
    // The last shows the most detail, as the server draws it.
    onDrawings: (drawings) => {
      drawing.querySelector(":scope > svg")?.remove();
      drawing.insertAdjacentHTML("afterbegin", drawings.at(-1)!.svg);
    },
    onSlow: createRenderMark(drawing),
  });
  const anchor = (at && view.posAtCoords(at)) ?? source.trimEnd().length;
  view.dispatch({ selection: { anchor } });
  if (keepFocus) view.focus();
  return () => view.state.doc.toString();
}

function hero(): void {
  const panel = byId("hero-panel");
  const pre = byId("hero-source");
  const drawing = byId("hero-drawing");
  const lines = [...pre.querySelectorAll<HTMLElement>(".line")];
  const texts = [...pre.querySelectorAll<HTMLElement>(".line > .text")];
  const source = texts.map((t) => t.textContent ?? "").join("\n");
  highlight(texts, source);
  scheduleTyping(panel, lines, drawing, source);

  let edited: (() => string) | null = null;
  let starting = false;
  const activate = (event: Event): void => {
    if (starting) return;
    starting = true;
    const at = event instanceof PointerEvent ? { x: event.clientX, y: event.clientY } : null;
    void goLive(panel, pre, drawing, source, at).then((text) => (edited = text));
  };
  pre.addEventListener("pointerdown", activate);
  pre.addEventListener("focus", activate);

  carrySources(document, (key) => {
    if (key === "hero") {
      const text = edited?.();
      return text !== undefined && text !== source ? text : null;
    }
    const template = document.getElementById(`source-${key}`);
    return template instanceof HTMLTemplateElement ? template.content.textContent : null;
  });
}

function levels(): void {
  const code = byId("levels-source");
  highlight([code], code.textContent ?? "");
  const tablist = required(byId("levels"), '[role="tablist"]');
  const open = (tab: HTMLElement): void => {
    selectTab(tablist, tab);
    for (const other of tablist.children) {
      byId(other.getAttribute("aria-controls") ?? "").hidden = other !== tab;
    }
  };
  for (const panel of document.querySelectorAll<HTMLElement>(".level")) panel.tabIndex = 0;
  moveWithKeys(tablist, open);
  for (const tab of tablist.querySelectorAll<HTMLElement>('[role="tab"]')) tab.addEventListener("click", () => open(tab));
  open(required(tablist, '[aria-selected="true"]'));
  tablist.hidden = false;
}

startMotion(reducedMotion.matches);
watchScroll(document.querySelector<HTMLElement>(".site-header") ?? document.body);
const pill = document.querySelector<HTMLElement>(".word-pill");
if (pill) cycleWords(pill);
for (const sheet of document.querySelectorAll<HTMLElement>(".code-sheet")) dressSheet(sheet);
hero();
levels();
