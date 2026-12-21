// Entry point of the landing bundle (/static/dist/landing/main.js): the header
// that turns white on scroll, the cycling headline word, and the hero, which
// types itself in and becomes a live editor once the visitor clicks or types.
import "../shared/base.css";
import "../shared/code.css";
import "./style.css";
import { tokenSpans } from "../shared/highlight.ts";
import { byId } from "../shared/dom.ts";
import { typingSchedule } from "./typing.ts";
import { carrySources } from "./carry.ts";

const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
const WORD_MS = 2500;

// Header: white ground once the page has scrolled.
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

// Static highlighting of the hero source, with the same token classes as the editor.
function highlight(lines: HTMLElement[], source: string): void {
  const spans = tokenSpans(source);
  let offset = 0;
  for (const line of lines) {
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

// The typing intro: each line and each part of the drawing gets its --d delay.
function scheduleTyping(panel: HTMLElement, lines: HTMLElement[], drawing: HTMLElement, source: string): void {
  const plan = typingSchedule(source);
  lines.forEach((line, i) => line.style.setProperty("--d", `${plan.lines[i] ?? 0}s`));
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

// The live editor replaces the typing intro on the first click, tap or focus.
async function goLive(panel: HTMLElement, pre: HTMLElement, drawing: HTMLElement, source: string): Promise<() => string> {
  const [{ createEditor }, { createCompileLoop }] = await Promise.all([
    import("../shared/editor.ts"),
    import("../shared/compile.ts"),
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
    lineWrapping: window.matchMedia("(max-width: 600px)").matches,
    onChange: () => loop?.schedule(),
  });
  loop = createCompileLoop({
    view,
    problems: byId("hero-problems"),
    sheet: drawing,
    onDrawing: (svg) => {
      drawing.innerHTML = svg;
    },
  });
  if (keepFocus) view.focus();
  return () => view.state.doc.toString();
}

function hero(): void {
  const panel = byId("hero-panel");
  const pre = byId("hero-source");
  const drawing = byId("hero-drawing");
  const lines = [...pre.querySelectorAll<HTMLElement>(".line")];
  const source = lines.map((l) => l.textContent ?? "").join("\n") + "\n";
  highlight(lines, source);
  scheduleTyping(panel, lines, drawing, source);

  let edited: (() => string) | null = null;
  let starting = false;
  const activate = (): void => {
    if (starting) return;
    starting = true;
    void goLive(panel, pre, drawing, source).then((text) => (edited = text));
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

watchScroll(document.querySelector<HTMLElement>(".site-header") ?? document.body);
const pill = document.querySelector<HTMLElement>(".word-pill");
if (pill) cycleWords(pill);
hero();
