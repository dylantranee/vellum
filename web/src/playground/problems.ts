import { byId, required } from "../shared/dom.ts";
import { countLabel, problemsHead, stillCollapsed, type Collapsed, type Counts } from "../core/problems.ts";

export interface ProblemsHeader {
  update(counts: Counts): void;
}

export function createProblemsHeader(panel: HTMLElement): ProblemsHeader {
  const list = byId("problems");
  const plain = required(panel, "p.problems-head");
  const toggle = byId("problems-toggle");
  const labels = panel.querySelectorAll<HTMLElement>(".problems-label");
  let counts: Counts = { errors: 0, warnings: 0 };
  let collapsed: Collapsed = { errors: false, warnings: false };

  const listed = (): keyof Counts => (counts.errors ? "errors" : "warnings");

  function render(): void {
    const kind = listed();
    const head = problemsHead({ count: counts[kind], collapsed: collapsed[kind] });
    panel.dataset.kind = kind;
    list.ariaLabel = kind === "errors" ? "Problems" : "Warnings";
    plain.hidden = head !== "plain";
    toggle.hidden = head !== "expanded" && head !== "collapsed";
    toggle.setAttribute("aria-expanded", String(head !== "collapsed"));
    list.hidden = head === "collapsed";
  }

  toggle.addEventListener("click", () => {
    collapsed = { ...collapsed, [listed()]: toggle.getAttribute("aria-expanded") === "true" };
    render();
  });

  return {
    update(next) {
      counts = next;
      collapsed = stillCollapsed(collapsed, next);
      for (const label of labels) label.textContent = countLabel(next);
      render();
    },
  };
}
