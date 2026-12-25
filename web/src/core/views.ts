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

const ONLY = "diagram";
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

/** The first of `wanted` that is still there, otherwise the first tab's. */
export function openKey(views: readonly View[], wanted: readonly string[]): string | null {
  const known = wanted.find((key) => views.some((view) => view.key === key));
  return known ?? grouped(views, "")[0]?.views[0].key ?? null;
}

/** The drawing an edit added, if it added one and took none away. The context that comes with
 *  the first system of a landscape doesn't count: the landscape shows that system too. */
export function addedKey(before: readonly View[], after: readonly View[]): string | null {
  let known = before.map((view) => view.key);
  // A file's only drawing gets another key once there are more.
  if (known.length === 1 && known[0] === ONLY && after.length > 1) {
    known = [(after.find((view) => kindOf(view) === "context") ?? after[0]).key];
  }
  if (!known.length || !known.every((key) => after.some((view) => view.key === key))) return null;
  const added = after.filter((view) => !known.includes(view.key));
  if (added.length !== 1) return null;
  const [view] = added;
  const comesAlong =
    kindOf(view) === "context" && known.includes("landscape") && !before.some((v) => kindOf(v) === "context");
  return comesAlong ? null : view.key;
}

/** As `vellum build` names it, before the extension. */
export function exportName(file: string, key: string, drawings: number): string {
  const stem = file.replace(/\.[^.]*$/, "") || "diagram";
  return drawings > 1 ? `${stem}-${key}` : stem;
}
