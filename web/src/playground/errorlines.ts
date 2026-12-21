// The line number of each line with an error turns red (docs/design.md, "Error"):
// a gutter class on every line that holds a lint diagnostic.
import { RangeSet, StateField, type Extension } from "@codemirror/state";
import { GutterMarker, gutterLineClass } from "@codemirror/view";
import { forEachDiagnostic, setDiagnosticsEffect } from "@codemirror/lint";

const errorLine = new (class extends GutterMarker {
  override elementClass = "cm-error-line";
})();

const errorLines = StateField.define<RangeSet<GutterMarker>>({
  create: () => RangeSet.empty,
  update(value, tr) {
    if (!tr.effects.some((e) => e.is(setDiagnosticsEffect))) return value.map(tr.changes);
    const starts = new Set<number>();
    forEachDiagnostic(tr.state, (d) => {
      if (d.severity === "error") starts.add(tr.state.doc.lineAt(d.from).from);
    });
    return RangeSet.of([...starts].sort((a, b) => a - b).map((from) => errorLine.range(from)));
  },
  provide: (field) => gutterLineClass.from(field),
});

export const errorLineNumbers: Extension = errorLines;
