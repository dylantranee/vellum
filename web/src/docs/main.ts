// Entry point of the docs bundle ("docs/main.js" in the build manifest), whose CSS also styles
// the 404 page. Colours the code blocks and fills in the current section in the contents. On a
// phone the row scrolls sideways to keep that chip in view.
import "../shared/base.css";
import "../shared/code.css";
import "./style.css";
import { currentSection } from "../core/section.ts";
import { highlighted } from "../shared/spans.ts";

for (const code of document.querySelectorAll<HTMLElement>(".reference pre code")) {
  code.replaceChildren(...highlighted(code.textContent ?? ""));
}

const contents = document.querySelector<HTMLElement>("nav.contents");
const links = contents ? [...contents.querySelectorAll<HTMLAnchorElement>("a[href^='#']")] : [];
const sections = links
  .map((link) => ({ link, heading: document.getElementById(decodeURIComponent(link.hash.slice(1))) }))
  .filter((section): section is { link: HTMLAnchorElement; heading: HTMLElement } => section.heading !== null);

let current: HTMLAnchorElement | null = null;

let chosen: number | null = null;

function markCurrent(): void {
  const index = currentSection({
    tops: sections.map(({ heading }) => heading.getBoundingClientRect().top),
    line: window.innerHeight / 3,
    atEnd: window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2,
    chosen,
  });
  const reached = sections[index]?.link ?? null;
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
  const choose = (index: number): void => {
    chosen = index < 0 ? null : index;
    schedule();
  };
  sections.forEach(({ link }, index) => link.addEventListener("click", () => choose(index)));
  for (const event of ["wheel", "touchmove", "pointerdown", "keydown"]) {
    window.addEventListener(event, () => (chosen = null), { passive: true });
  }
  choose(sections.findIndex(({ link }) => link.hash === location.hash));
  markCurrent();
}
