// Entry point of the docs bundle (/static/dist/docs/main.js), whose CSS also styles
// the 404 page. Fills in the current section in the contents (a card on desktop,
// a chip row on a phone, docs/design.md "Docs"): the last ## heading that has
// scrolled past the top of the window, or the first one above it. On a phone the row scrolls sideways to
// keep that chip in view.
import "../shared/base.css";
import "./style.css";

const contents = document.querySelector<HTMLElement>("nav.contents");
const links = contents ? [...contents.querySelectorAll<HTMLAnchorElement>("a[href^='#']")] : [];
const sections = links
  .map((link) => ({ link, heading: document.getElementById(decodeURIComponent(link.hash.slice(1))) }))
  .filter((section): section is { link: HTMLAnchorElement; heading: HTMLElement } => section.heading !== null);

let current: HTMLAnchorElement | null = null;

function markCurrent(): void {
  // A heading counts as reached once it is in the top third of the window.
  const line = window.innerHeight / 3;
  // Above the first heading (the intro) the first section counts, as on the boards.
  let reached: HTMLAnchorElement | null = sections[0]?.link ?? null;
  for (const { link, heading } of sections) {
    if (heading.getBoundingClientRect().top <= line) reached = link;
  }
  // At the foot of the page the last sections may never reach the line.
  const atEnd = window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2;
  if (atEnd && sections.length > 0) reached = sections[sections.length - 1].link;
  if (reached === current) return;
  current?.removeAttribute("aria-current");
  current = reached;
  if (!current || !contents) return;
  current.setAttribute("aria-current", "location");
  if (contents.scrollWidth > contents.clientWidth) {
    const left = current.offsetLeft - (contents.clientWidth - current.offsetWidth) / 2;
    contents.scrollTo({ left, behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
  }
}

if (sections.length > 0) {
  let queued = false;
  const schedule = (): void => {
    if (queued) return;
    queued = true;
    requestAnimationFrame(() => {
      queued = false;
      markCurrent();
    });
  };
  window.addEventListener("scroll", schedule, { passive: true });
  window.addEventListener("resize", schedule);
  markCurrent();
}
