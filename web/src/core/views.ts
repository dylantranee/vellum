// Pure: the drawings of one file as the playground's tabs. Component drawings share
// one tab at the end, since a file can have one per container.

export interface View {
  /** "context-mangahub", as in the CLI's file names. */
  key: string;
  label: string;
}

export interface ViewTab<V extends View = View> {
  label: string;
  /** More than one opens a menu. */
  views: V[];
}

const isComponents = (view: View): boolean => view.key.startsWith("components-");

function grouped<V extends View>(views: readonly V[], components: string): ViewTab<V>[] {
  const tabs = views.filter((view) => !isComponents(view)).map((view) => ({ label: view.label, views: [view] }));
  const shared = views.filter(isComponents);
  return shared.length ? [...tabs, { label: components, views: shared }] : tabs;
}

/** None when there is nothing to switch between. `components` labels the shared one. */
export function viewTabs<V extends View>(views: readonly V[], components: string): ViewTab<V>[] {
  return views.length > 1 ? grouped(views, components) : [];
}

export function tabLabel(tab: ViewTab, open: string): string {
  if (tab.views.length === 1) return tab.label;
  return tab.views.find((view) => view.key === open)?.label ?? tab.label;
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
