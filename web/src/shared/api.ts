// The JSON the playground's server sends: GET /example, GET /language and
// POST /compile. These mirror the FastAPI adapter's responses; the language words
// themselves arrive as data and never appear here.

/** GET /example */
export interface ExampleResponse {
  source: string;
}

/** One attribute and its allowed values; `choices` is null when any value goes. */
export interface AttributeReference {
  name: string;
  choices: string[] | null;
  /** For a free-form attribute, an example value as written in source. */
  example: string | null;
}

/** The placement words, field by field as LanguageReference names them. */
export interface PlacementReference {
  directions: string[];
  alignments: string[];
  gap: string;
  axes: string[];
  gap_example: string | null;
  /** One example relation per axis, in the order of axes. */
  axis_examples: string[] | null;
}

/** GET /language: asdict(LanguageReference), built from the parser's own tables. */
export interface LanguageReference {
  statements: string[];
  /** Attribute lists keyed by statement keyword, plus one for the arrow. */
  attributes: Record<string, AttributeReference[]>;
  placement: PlacementReference;
  relationship_arrow: string;
  theme_targets: string[];
}

/** One compile error; line and col are 1-based, and 0 when there is no position. */
export interface SourceError {
  message: string;
  line: number;
  col: number;
  /** Code points the error covers, when known. */
  length?: number | null;
  snippet: string;
  suggestion: string | null;
  /** The line the suggested element is declared on. */
  suggestion_line?: number | null;
}

/** Counts of the compiled model, keyed by what they count. */
export type DiagramSummary = Record<string, number>;

/** POST /compile, 200: the drawing. */
export interface CompileSuccess {
  svg: string;
  warnings: string[];
  summary: DiagramSummary;
}

/** POST /compile, 422 (the source does not compile) or 400 (the request is malformed). */
export interface CompileFailure {
  errors: SourceError[];
}

export type CompileResponse = CompileSuccess | CompileFailure;

export async function fetchJson<T>(input: RequestInfo, init?: RequestInit): Promise<T> {
  const res = await fetch(input, init);
  return (await res.json()) as T;
}
