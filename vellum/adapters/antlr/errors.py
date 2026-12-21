"""Collects ANTLR syntax errors as ``DiagramError``s with 1-based line and column,
a source snippet, a message in the language's own words and, for a misspelled
keyword, a suggestion."""

from __future__ import annotations

from antlr4 import Token
from antlr4.error.ErrorListener import ErrorListener
from antlr4.error.Errors import NoViableAltException

from vellum.adapters.antlr.diagnostics import snippet, suggest
from vellum.adapters.antlr.generated.VellumParser import VellumParser
from vellum.adapters.antlr.vocabulary import ATTRIBUTES, RELATIONSHIP
from vellum.application.dto import DiagramError

KEYWORDS = [
    name.strip("'")
    for name in VellumParser.literalNames
    if name.strip("'").replace("-", "").isalpha()
]

_LEXER_ERROR = "token recognition error at: "

_LITERAL = {name.strip("'"): i for i, name in enumerate(VellumParser.literalNames)}

NAME_IN_QUOTES = 'expected a name in quotes, e.g. "Reader"'

_ATTRIBUTE_NAMES = {name for _, names in ATTRIBUTES.values() for name in names}
_VALUE_TOKENS = {VellumParser.STRING, VellumParser.HEX, VellumParser.NUMBER, VellumParser.ID}
_STATEMENT_STARTS = {
    *(_LITERAL[kind] for kind, _ in ATTRIBUTES.values() if kind != RELATIONSHIP),
    VellumParser.ID,
}
_TOKEN_WORDS = {
    VellumParser.STRING: "a string in quotes",
    VellumParser.ID: "an id",
    VellumParser.NUMBER: "a number",
    VellumParser.HEX: "a color",
    VellumParser.AXIS: "'x:' or 'y:'",
}


def _previous_default(stream, token):
    """The nearest token before ``token`` on the default channel, skipping
    hidden ones such as comments, or None at the start of input."""
    index = token.tokenIndex - 1
    while index >= 0:
        previous = stream.get(index)
        if previous.channel == Token.DEFAULT_CHANNEL:
            return previous
        index -= 1
    return None


def _misspelled_keyword(recognizer, offending):
    """The ID token at or just before ``offending`` that is close to a keyword,
    with that keyword."""
    if offending is None or not hasattr(recognizer, "getTokenStream"):
        return None
    stream = recognizer.getTokenStream()
    candidates = [offending]
    previous = _previous_default(stream, offending)
    if previous is not None:
        candidates.insert(0, previous)
    for token in candidates:
        before = _previous_default(stream, token)
        if before is not None and before.text in _BEFORE_ID:
            continue
        if token.type == VellumParser.ID:
            keyword = suggest(token.text, KEYWORDS)
            if keyword is not None:
                return token, keyword
    return None


_BEFORE_ID = {
    "person", "container", "system", "theme", "->", "=",
    "right-of", "left-of", "above", "below",
    "align-left", "align-right", "align-center", "align-top", "align-bottom", "align-middle",
}


def _before_eof(recognizer, offending):
    """The last real token when ``offending`` is end of input, else None."""
    if offending is None or offending.type != Token.EOF or offending.tokenIndex == 0:
        return None
    if not hasattr(recognizer, "getTokenStream"):
        return None
    return _previous_default(recognizer.getTokenStream(), offending)


def _missing_before(recognizer, offending, missing: bool):
    """For a missing token, the last real token when ``offending`` starts a
    later line, else None."""
    if offending is None or not missing or not hasattr(recognizer, "getTokenStream"):
        return None
    previous = _previous_default(recognizer.getTokenStream(), offending)
    if previous is None or previous.line >= offending.line:
        return None
    return previous


def _enclosing(recognizer, context_type):
    ctx = recognizer._ctx
    while ctx is not None and not isinstance(ctx, context_type):
        ctx = ctx.parentCtx
    return ctx


def _after(stream, token) -> str:
    """How the token before ``token`` reads in "after '...'": an attribute's
    '=' takes its name with it."""
    previous = _previous_default(stream, token)
    if previous is None:
        return ""
    if previous.text == "=":
        name = _previous_default(stream, previous)
        return f"{name.text}=" if name is not None else "="
    return previous.text


def _either(words: list[str]) -> str:
    return words[0] if len(words) == 1 else f"{', '.join(words[:-1])} or {words[-1]}"


def _token_word(token_type: int) -> str:
    if token_type in _TOKEN_WORDS:
        return _TOKEN_WORDS[token_type]
    return VellumParser.literalNames[token_type]


def _shown(token) -> str:
    return "end of input" if token.type == Token.EOF else f"'{token.text}'"


def _plain(recognizer, offending, e) -> str:
    """A syntax error in the language's own words, chosen by what the parser
    expected and the rule it was in."""
    stream = recognizer.getTokenStream()
    at_end = offending.type == Token.EOF
    after = _after(stream, offending)
    if isinstance(e, NoViableAltException):
        if isinstance(recognizer._ctx, VellumParser.PlacementContext):
            return f"expected a number or a placement after '{after}'"
        return f"unexpected {_shown(offending)}"
    expected = set(recognizer.getExpectedTokens()) - {Token.EOF}
    system = _enclosing(recognizer, VellumParser.SystemDeclContext)
    if system is not None and _LITERAL['}'] in expected:
        if at_end:
            return f"missing '}}' to close system '{system.ID().getText()}'"
        if offending.type in _STATEMENT_STARTS:
            return "only containers can go inside a system"
        return f"unexpected {_shown(offending)}"
    if expected == {VellumParser.STRING}:
        if _enclosing(recognizer, VellumParser.RelationshipDeclContext) is not None:
            return "expected a description in quotes"
        return NAME_IN_QUOTES
    if expected == {VellumParser.ID}:
        if offending.type == VellumParser.NUMBER:
            return "an id must start with a letter or '_'"
        return f"expected an element id after '{after}'"
    if expected == {VellumParser.NUMBER}:
        return f"expected a number after '{after}'"
    if isinstance(recognizer._ctx, VellumParser.ValueContext):
        return f"expected a value after '{after}'"
    if expected == {_LITERAL['=']}:
        return f"missing '=' after '{after}'"
    if expected == {_LITERAL['->']}:
        if after in _ATTRIBUTE_NAMES and (at_end or offending.type in _VALUE_TOKENS):
            return f"missing '=' after '{after}'"
        return f"expected '->' after '{after}'"
    if isinstance(recognizer._ctx, VellumParser.ThemeDeclContext):
        kinds = [k for k, _ in ATTRIBUTES.values() if k not in (RELATIONSHIP, "theme")]
        return f"expected {_either(kinds)} after 'theme'"
    if isinstance(recognizer._ctx, VellumParser.DiagramContext) or not expected:
        return f"unexpected {_shown(offending)}"
    words = _either(sorted(_token_word(t) for t in expected))
    if at_end:
        return f"expected {words} after '{after}'"
    return f"unexpected {_shown(offending)}; expected {words}"


def _lexer_message(source: str, line: int, column: int, msg: str) -> tuple[str, str | None, int]:
    """The message, suggestion and length for a character the lexer cannot
    start a token with."""
    char = msg[len(_LEXER_ERROR) + 1 : -1][:1]
    text = source.splitlines()[line - 1] if source else ""
    if char == '"':
        return "missing closing '\"'", None, max(len(text) - column, 1)
    if char == "#" and not text[:column].strip():
        return "unexpected character '#'", "//", 1
    return f"unexpected character '{char}'", None, 1


class CollectingErrorListener(ErrorListener):
    def __init__(self, source: str = "") -> None:
        self.source = source
        self.errors: list[DiagramError] = []

    def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e) -> None:  # noqa: N802
        length = len(offendingSymbol.text) if offendingSymbol is not None else 1
        suggestion = None
        missing = msg.startswith("missing ")
        if offendingSymbol is None and msg.startswith(_LEXER_ERROR):
            msg, suggestion, length = _lexer_message(self.source, line, column, msg)
        else:
            msg = _plain(recognizer, offendingSymbol, e)
        previous = _before_eof(recognizer, offendingSymbol)
        if previous is None:
            previous = _missing_before(recognizer, offendingSymbol, missing)
        if previous is not None:
            line, column, length = previous.line, previous.column + len(previous.text), 1
        typo = _misspelled_keyword(recognizer, offendingSymbol)
        if typo is not None:
            token, suggestion = typo
            line, column, length = token.line, token.column, len(token.text)
            msg = f"unknown keyword '{token.text}'"
        self.errors.append(
            DiagramError(
                msg, line, column + 1, snippet(self.source, line, column + 1, length), suggestion, length
            )
        )
