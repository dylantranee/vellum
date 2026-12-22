// Motion below the hero (docs/design.md, "Landing page"): S5 edge fades, E1 and
// E3 reveals, E4 drawings scaling up and S3 drawings playing in. The styles are in
// landing/style.css; without JS, or under reduced motion, everything stays put.
import { playSchedule, staggerDelays } from "../core/reveal.ts";

const PLAY_AFTER_MS = 120;
const FADE_PX = 24;

// S5 runs under reduced motion too: the fade is a cue, not movement.
function edgeFade(row: HTMLElement): void {
  const style = getComputedStyle(row);
  const wrap = document.createElement("div");
  wrap.className = "edge-fade";
  for (const p of ["margin-top", "margin-right", "margin-bottom", "margin-left", "flex", "align-self", "order"]) {
    wrap.style.setProperty(p, style.getPropertyValue(p));
  }
  row.style.margin = "0";
  const ground = style.backgroundColor;
  wrap.style.setProperty("--fade-ground", ground === "rgba(0, 0, 0, 0)" ? "var(--ground)" : ground);
  wrap.style.setProperty("--fade-radius", style.borderTopLeftRadius);
  const [start, end] = ["start", "end"].map((side) => {
    const cover = document.createElement("span");
    cover.className = `edge-fade-cover ${side}`;
    cover.setAttribute("aria-hidden", "true");
    return cover;
  });
  row.replaceWith(wrap);
  wrap.append(row, start, end);
  const update = (): void => {
    const more = row.scrollWidth - row.clientWidth;
    start.style.opacity = more > 1 ? String(Math.min(row.scrollLeft / FADE_PX, 1)) : "0";
    end.style.opacity = more > 1 ? String(Math.min((more - row.scrollLeft) / FADE_PX, 1)) : "0";
  };
  row.addEventListener("scroll", update, { passive: true });
  new ResizeObserver(update).observe(row);
  update();
}

function edgeKey(el: Element): string {
  return `${el.getAttribute("data-from")}->${el.getAttribute("data-to")}`;
}

// S3: the boundary, then each box, then the arrows with their labels.
function schedulePlay(svg: SVGSVGElement): void {
  const set = (el: Element, ms: number): void => (el as SVGElement).style.setProperty("--play", `${ms}ms`);
  const boxes = [...svg.querySelectorAll("[data-id]:not(.vellum-boundary)")];
  const edges = [...svg.querySelectorAll("path.vellum-edge")];
  const labels = [...svg.querySelectorAll("[data-edge]")];
  const plan = playSchedule(
    boxes.length,
    edges.map(edgeKey),
    labels.map((el) => (el.getAttribute("data-edge") ?? "").replace(/#\d+$/, "")),
  );
  for (const el of svg.querySelectorAll(".vellum-boundary")) set(el, plan.boundary);
  boxes.forEach((el, i) => set(el, plan.boxes[i]));
  edges.forEach((el, i) => set(el, plan.edges[i]));
  labels.forEach((el, i) => set(el, plan.labels[i]));
}

function beforeInPageOrder(a: Element, b: Element): number {
  return a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING ? -1 : 1;
}

export function startMotion(reducedMotion: boolean): void {
  document.querySelectorAll<HTMLElement>(".comparison, .section .code").forEach(edgeFade);
  if (reducedMotion) return;
  document.documentElement.classList.add("js-motion");

  // E3 for the How it works and Examples headings, steps and cards; E1 for every other section.
  const items: HTMLElement[] = [];
  for (const section of document.querySelectorAll<HTMLElement>("main > .section")) {
    if (section.id === "how" || section.id === "examples") {
      items.push(...section.querySelectorAll<HTMLElement>(":scope > h2, .step, .example"));
    } else {
      items.push(section);
    }
  }
  for (const item of items) item.classList.add("reveal");
  for (const svg of document.querySelectorAll<SVGSVGElement>(".example-drawing svg")) schedulePlay(svg);

  const entering = new IntersectionObserver(
    (entries) => {
      const arrived = entries.filter((e) => e.isIntersecting).map((e) => e.target as HTMLElement);
      arrived.sort(beforeInPageOrder);
      const delays = staggerDelays(arrived.length);
      arrived.forEach((el, i) => {
        el.style.setProperty("--stagger", `${delays[i]}ms`);
        el.classList.add("is-in");
        entering.unobserve(el);
      });
    },
    { rootMargin: "0px 0px -10% 0px" },
  );
  for (const item of items) entering.observe(item);

  // S3 starts once the drawing itself is 40 % on screen, a beat after its card.
  const playing = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        playing.unobserve(entry.target);
        const card = entry.target.closest<HTMLElement>(".example");
        if (!card) continue;
        const wait = parseFloat(card.style.getPropertyValue("--stagger")) || 0;
        setTimeout(() => card.classList.add("is-playing"), wait + PLAY_AFTER_MS);
      }
    },
    { threshold: 0.4 },
  );
  for (const drawing of document.querySelectorAll(".example-drawing")) playing.observe(drawing);
}
