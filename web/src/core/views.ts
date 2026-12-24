// Pure: the drawings of one file as the playground's tabs. Several drawings of a kind
// share one tab, where the first of them is; component drawings come last.

export interface View {
  /** "context-mangahub", as in the CLI's file names. */
  key: string;
  label: string;
}

export interface ViewTab<V extends View = View> {
  /** "context", or the key of a drawing that is the only one of its kind. */
  id: string;
  label: string;
  /** More than one opens a menu. */
  views: V[];
}

const COMPONENTS = "components";
const SHARING = ["context", "containers", COMPONENTS];
// The compiler writes "Context - Shop" when there are several.
const SEPARATOR = " - ";

const kindOf = (view: View): string => view.key.split("-", 1)[0];

function grouped<V extends View>(views: readonly V[], components: string): ViewTab<V>[] {
  const kinds = [...new Set(views.map(kindOf))];
  const last = kinds.filter((kind) => kind === COMPONENTS);
  return [...kinds.filter((kind) => kind !== COMPONENTS), ...last].flatMap((kind) => {
    const own = views.filter((view) => kindOf(view) === kind);
    if (kind === COMPONENTS) return [{ id: own.length > 1 ? kind : own[0].key, label: components, views: own }];
    if (own.length > 1 && SHARING.includes(kind)) {
      return [{ id: kind, label: own[0].label.split(SEPARATOR, 1)[0], views: own }];
    }
    return own.map((view) => ({ id: view.key, label: view.label, views: [view] }));
  });
}

/** None when there is nothing to switch between. `components` labels the tab of those. */
export function viewTabs<V extends View>(views: readonly V[], components: string): ViewTab<V>[] {
  return views.length > 1 ? grouped(views, components) : [];
}

export function tabLabel(tab: ViewTab, open: string): string {
  if (tab.views.length === 1) return tab.label;
  return tab.views.find((view) => view.key === open)?.label ?? tab.label;
}

/** In the menu of a tab, whose label already says the kind. */
export function menuLabel(tab: ViewTab, view: View): string {
  const kind = tab.label + SEPARATOR;
  return tab.id !== COMPONENTS && view.label.startsWith(kind) ? view.label.slice(kind.length) : view.label;
}

export function openKey(views: readonly View[], chosen: string | null): string | null {
  if (views.some((view) => view.key === chosen)) return chosen;
  return grouped(views, "")[0]?.views[0].key ?? null;
}

/** As `vellum build` names it, before the extension. */
export function exportName(file: string, key: string, drawings: number): string {
  const stem = file.replace(/\.[^.]*$/, "") || "diagram";
  return drawings > 1 ? `${stem}-${key}` : stem;
}
