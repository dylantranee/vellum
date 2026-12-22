"""Collects ANTLR syntax errors as ``DiagramError``s with 1-based line and column,
a source snippet, a message in the language's own words and, for a misspelled
keyword, a suggestion."""

from __future__ import annotations

import re
import unicodedata

from antlr4 import Token
from antlr4.error.ErrorListener import ErrorListener
from antlr4.error.Errors import FailedPredicateException, NoViableAltException

from vellum.adapters.antlr.diagnostics import either, snippet, suggest
from vellum.application.snippets import source_lines
from vellum.adapters.antlr.generated.VellumParser import VellumParser
from vellum.adapters.antlr.vocabulary import ATTRIBUTES, RELATIONSHIP
from vellum.application.dto import DiagramError
from vellum.domain.model.values import Alignment, Direction

KEYWORDS = [
    name.strip("'")
    for name in VellumParser.literalNames
    if name.strip("'").replace("-", "").isalpha()
]

_LEXER_ERROR = "token recognition error at: "

_LITERAL = {name.strip("'"): i for i, name in enumerate(VellumParser.literalNames)}

_ATTRIBUTE_NAMES = {name for _, names in ATTRIBUTES.values() for name in names}
_VALUE_TOKENS = {VellumParser.STRING, VellumParser.HEX, VellumParser.NUMBER, VellumParser.ID}
_STATEMENT_STARTS = {
    *(_LITERAL[kind] for kind, _ in ATTRIBUTES.values() if kind != RELATIONSHIP),
    VellumParser.ID,
    VellumParser.SOURCE,
}
_STATEMENT_KEYWORDS = [kind for kind, _ in ATTRIBUTES.values() if kind != RELATIONSHIP]
_KINDS = ["person", "container", "system"]
_PLACEMENT_KEYWORDS = [d.value for d in Direction] + [a.value for a in Alignment]
_HYPHENATED = [k for k in KEYWORDS if "-" in k]
_TOKEN_WORDS = {
    VellumParser.STRING: "a name in quotes",
    VellumParser.ID: "an element id",
    VellumParser.SOURCE: "an element id",
    VellumParser.SCOPE: "an element id",
    VellumParser.NUMBER: "a number",
    VellumParser.HEX: "a color",
    VellumParser.AXIS: "x: or y:",
}
_KEYWORD_TYPES = {_LITERAL[k] for k in KEYWORDS}
_DIRECTIONS = [Direction.RIGHT_OF, Direction.LEFT_OF, Direction.ABOVE, Direction.BELOW]
_IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_CURLY_QUOTES = "\u201c\u201d\u201e\u201f"


def previous_default(stream, token):
    """The nearest token before ``token`` on the default channel, skipping
    hidden ones such as comments, or None at the start of input."""
    index = token.tokenIndex - 1
    while index >= 0:
        previous = stream.get(index)
        if previous.channel == Token.DEFAULT_CHANNEL:
            return previous
        index -= 1
    return None


def next_default(stream, token):
    """The nearest token after ``token`` on the default channel, or None."""
    for following in stream.tokens[token.tokenIndex + 1 :]:
        if following.channel == Token.DEFAULT_CHANNEL:
            return None if following.type == Token.EOF else following
    return None


def _expected(recognizer, e) -> set[int]:
    tokens = e.getExpectedTokens() if e is not None and e.offendingState >= 0 else recognizer.getExpectedTokens()
    return set(tokens)


def _keywords_starting(recognizer, token) -> list[str]:
    """The keywords that can stand where ``token`` starts a statement: a
    statement keyword, or a placement keyword continuing a person or container
    on the same line or an indented one."""
    words = list(_STATEMENT_KEYWORDS)
    diagram = _enclosing(recognizer, VellumParser.DiagramContext)
    statements = diagram.statement() if diagram is not None else []
    if len(statements) >= 2 and token.column > 0:
        previous = statements[-2]
        if previous.personDecl() is not None or previous.containerDecl() is not None:
            words += _PLACEMENT_KEYWORDS
    return words


def _misspelled_keyword(recognizer, offending, e):
    """An ID token that is close to a keyword that fits where it stands, with
    that keyword: ``offending`` itself, or the id a statement started with."""
    if offending is None or not hasattr(recognizer, "getTokenStream"):
        return None
    if isinstance(e, FailedPredicateException):
        return None
    expected = _expected(recognizer, e)
    if offending.type == VellumParser.ID:
        keyword = suggest(offending.text, [k for k in KEYWORDS if _LITERAL[k] in expected])
        if keyword is not None:
            return offending, keyword
    statement = recognizer._ctx
    if isinstance(statement, VellumParser.RelationshipDeclContext) and expected == {_LITERAL["->"]}:
        source = statement.start
        keyword = suggest(source.text, _keywords_starting(recognizer, source))
        if keyword is not None:
            return source, keyword
    return None


def _before_eof(recognizer, offending):
    """The last real token when ``offending`` is end of input, else None."""
    if offending is None or offending.type != Token.EOF or offending.tokenIndex == 0:
        return None
    if not hasattr(recognizer, "getTokenStream"):
        return None
    return previous_default(recognizer.getTokenStream(), offending)


def _missing_before(recognizer, offending, message: str):
    """For a message about a missing token, the last real token when
    ``offending`` starts a later line, else None."""
    missing = message.startswith(("expected ", "missing "))
    if offending is None or not missing or not hasattr(recognizer, "getTokenStream"):
        return None
    previous = previous_default(recognizer.getTokenStream(), offending)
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
    previous = previous_default(stream, token)
    if previous is None:
        return ""
    if previous.text == "=":
        name = previous_default(stream, previous)
        return f"{name.text}=" if name is not None else "="
    return previous.text


def _closed_later(stream, token) -> bool:
    """Whether a '}' follows ``token`` before the next '{' or the end of input."""
    for following in stream.tokens[token.tokenIndex :]:
        if following.type == _LITERAL["}"]:
            return True
        if following.type == _LITERAL["{"]:
            return False
    return False


def _token_word(token_type: int, relationship: bool) -> str:
    if token_type == VellumParser.STRING and relationship:
        return "a description in quotes"
    if token_type in _TOKEN_WORDS:
        return _TOKEN_WORDS[token_type]
    literal = VellumParser.literalNames[token_type]
    return literal.strip("'") if token_type in _KEYWORD_TYPES else literal


def expected_words(token_types: set[int], relationship: bool = False) -> str:
    """What the parser expected, in the words the other messages use."""
    return either(sorted({_token_word(t, relationship) for t in token_types}))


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
    expected = _expected(recognizer, e) - {Token.EOF}
    system = _enclosing(recognizer, VellumParser.SystemDeclContext)
    if system is not None and _LITERAL['}'] in expected:
        if at_end:
            return f"missing '}}' to close system '{system.ID().getText()}'"
        if offending.type in _STATEMENT_STARTS:
            if not _closed_later(stream, offending):
                return f"missing '}}' to close system '{system.ID().getText()}'"
            return "only containers can go inside a system"
        return f"unexpected {_shown(offending)}"
    relationship = _enclosing(recognizer, VellumParser.RelationshipDeclContext) is not None
    if expected == {VellumParser.STRING}:
        if relationship:
            return "expected a description in quotes"
        return f'expected a name in quotes, e.g. "{after[:1].upper()}{after[1:]}"'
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
        line_ended = at_end or offending.type == VellumParser.SOURCE
        if after in _ATTRIBUTE_NAMES and (line_ended or offending.type in _VALUE_TOKENS):
            return f"missing '=' after '{after}'"
        return f"expected '->' after '{after}'"
    if isinstance(recognizer._ctx, VellumParser.ThemeKindContext):
        return f"expected {either(_KINDS)} after 'theme'"
    if isinstance(recognizer._ctx, VellumParser.DiagramContext) or not expected:
        return f"unexpected {_shown(offending)}"
    words = expected_words(expected, relationship)
    if at_end:
        return f"expected {words} after '{after}'"
    return f"unexpected {_shown(offending)}; expected {words}"


def _meant(recognizer, offending, e):
    """For a syntax error whose likely cause is known, the message, the token
    to report it at and a hint; else None."""
    if offending is None or offending.type == Token.EOF or not hasattr(recognizer, "getTokenStream"):
        return None
    stream = recognizer.getTokenStream()
    expected = _expected(recognizer, e)
    previous = previous_default(stream, offending)
    same_line = previous is not None and previous.line == offending.line
    if expected == {VellumParser.ID} and same_line:
        following = next_default(stream, offending)
        named = following is not None and following.type == VellumParser.STRING
        if offending.type in _KEYWORD_TYPES and (named or offending.text in _KINDS):
            return f"'{offending.text}' is a keyword", offending, None
        if offending.type == VellumParser.STRING and _IDENTIFIER.fullmatch(offending.text[1:-1]):
            hint = f"write {offending.text[1:-1]} without quotes"
            return _plain(recognizer, offending, e), offending, hint
    statement = recognizer._ctx
    if isinstance(statement, VellumParser.RelationshipDeclContext) and expected == {_LITERAL["->"]}:
        source = statement.start
        attribute = source.text in _ATTRIBUTE_NAMES
        if offending.type == VellumParser.STRING and previous is source and not attribute:
            return f"expected {either(_KINDS)} before '{source.text}'", source, None
        system = _system_closed_before(recognizer, source)
        if offending.type == _LITERAL["="] and system is not None:
            return f"attributes of system '{system}' go before '{{'", source, None
    if offending.type == _LITERAL["="] and _LITERAL["="] not in expected:
        return "expected an attribute name before '='", offending, None
    after_placement = previous is not None and previous.text in _PLACEMENT_KEYWORDS
    if offending.type == _LITERAL["gap"] and _LITERAL["gap"] not in expected and not after_placement:
        directions = either(d.value for d in _DIRECTIONS)
        return f"'gap' must follow {directions}", offending, None
    return None


def _system_closed_before(recognizer, token) -> str | None:
    """The id of the system whose '}' is the token just before ``token``."""
    previous = previous_default(recognizer.getTokenStream(), token)
    if previous is None or previous.type != _LITERAL["}"]:
        return None
    diagram = _enclosing(recognizer, VellumParser.DiagramContext)
    statements = diagram.statement() if diagram is not None else []
    system = statements[-2].systemDecl() if len(statements) >= 2 else None
    if system is None or system.stop is None or system.stop.tokenIndex != previous.tokenIndex:
        return None
    return system.ID().getText()


def _lexer_message(
    source: str, line: int, column: int, msg: str
) -> tuple[str, str | None, int, int]:
    """The message, suggestion, column and length for a character the lexer
    cannot start a token with."""
    lines = source_lines(source)
    text = lines[line - 1] if line <= len(lines) else ""
    char = text[column] if column < len(text) else msg[len(_LEXER_ERROR) + 1 : -1][:1]
    if char == '"':
        return "missing closing '\"'", None, column, max(len(text) - column, 1)
    if char == "#" and not text[:column].strip():
        return "unexpected character '#'", "//", column, 1
    if text.startswith("/*", column):
        return "unexpected '/*'; comments start with '//'", None, column, 2
    following = text[column + 1 : column + 2]
    if char == "-":
        # A hyphenated keyword lexes as an id, then a stray '-'.
        left = re.search(r"[A-Za-z_][A-Za-z0-9_]*$", text[:column])
        right = re.match(r"[A-Za-z0-9_-]*", text[column + 1 :]).group()
        if left is not None and right:
            word = f"{left.group()}-{right}"
            keyword = suggest(word, _HYPHENATED)
            if keyword is not None:
                return f"unknown keyword '{word}'", keyword, left.start(), len(word)
        if following.isdigit():
            return "numbers can't be negative", None, column, 1
    if char == "'" and re.search(r"\b(person|container|system)\s+[A-Za-z_]\w*\s*$", text[:column]):
        return "names use double quotes", None, column, 1
    if char == "\ufeff":
        return "unexpected byte-order mark", None, column, 1
    if char != " " and unicodedata.category(char)[0] in "CZ":
        return f"unexpected character U+{ord(char):04X}", None, column, 1
    if char == ">" or (char == "-" and not following.strip()):
        return f"unexpected character '{char}'", "->", column, 1
    if char in _CURLY_QUOTES or char == "'":
        return f"unexpected character '{char}'", '"', column, 1
    return f"unexpected character '{char}'", None, column, 1


class CollectingErrorListener(ErrorListener):
    def __init__(self, source: str = "") -> None:
        self.source = source
        self.errors: list[DiagramError] = []

    def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e) -> None:  # noqa: N802
        length = len(offendingSymbol.text) if offendingSymbol is not None else 1
        suggestion = None
        hint = None
        meant = None
        if offendingSymbol is None and msg.startswith(_LEXER_ERROR):
            msg, suggestion, column, length = _lexer_message(self.source, line, column, msg)
        else:
            meant = _meant(recognizer, offendingSymbol, e)
            msg = _plain(recognizer, offendingSymbol, e)
        if meant is not None:
            msg, token, hint = meant
            line, column, length = token.line, token.column, len(token.text)
        else:
            previous = _before_eof(recognizer, offendingSymbol)
            if previous is None:
                previous = _missing_before(recognizer, offendingSymbol, msg)
            if previous is not None:
                line, column, length = previous.line, previous.column + len(previous.text), 1
        typo = _misspelled_keyword(recognizer, offendingSymbol, e)
        if typo is not None:
            token, suggestion = typo
            line, column, length = token.line, token.column, len(token.text)
            msg, hint = f"unknown keyword '{token.text}'", None
        self.errors.append(
            DiagramError(
                msg,
                line,
                column + 1,
                snippet(self.source, line, column + 1, length),
                suggestion,
                length,
                hint=hint,
            )
        )
