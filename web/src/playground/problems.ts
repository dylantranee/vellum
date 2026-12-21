// The header row above the problem list (docs/design.md, "Playground", Error).
// It counts the errors; once the open list overflows its max height it becomes
// a toggle that collapses the list, until the errors are gone (core/problems.ts).
import { byId, required } from "../shared/dom.ts";
import { problemsHead, problemsLabel, stillCollapsed } from "../core/problems.ts";

export interface ProblemsHeader {
  /** Call after the list has been refilled, with the number of errors in it. */
  update(count: number): void;
}

export function createProblemsHeader(panel: HTMLElement): ProblemsHeader {
  const list = byId("problems");
  const plain = required(panel, "p.problems-head");
  const toggle = byId("problems-toggle");
  const labels = panel.querySelectorAll<HTMLElement>(".problems-label");
  let count = 0;
  let collapsed = false;

  function render(): void {
    // Measured open: a collapsed list still counts as overflowing if it would.
    list.hidden = false;
    const overflows = count > 0 && list.scrollHeight > list.clientHeight;
    const head = problemsHead({ count, overflows, collapsed });
    plain.hidden = head !== "plain";
    toggle.hidden = head !== "expanded" && head !== "collapsed";
    toggle.setAttribute("aria-expanded", String(head !== "collapsed"));
    list.hidden = head === "collapsed";
  }

  toggle.addEventListener("click", () => {
    collapsed = toggle.getAttribute("aria-expanded") === "true";
    render();
  });
  // A wider or narrower card changes how much of the list fits.
  new ResizeObserver(render).observe(panel.parentElement ?? panel);

  return {
    update(n) {
      count = n;
      collapsed = stillCollapsed(collapsed, n);
      for (const label of labels) label.textContent = problemsLabel(n);
      render();
    },
  };
}
