from __future__ import annotations

import re
import unicodedata

from antlr4 import Token
from antlr4.error.ErrorListener import ErrorListener
from antlr4.error.Errors import FailedPredicateException, NoViableAltException

from vellum.adapters.antlr.diagnostics import either, snippet, suggest
from vellum.application.snippets import source_lines
from vellum.adapters.antlr.generated.VellumParser import VellumParser
from vellum.adapters.antlr.vocabulary import ATTRIBUTES, VIEW_SIDES
from vellum.application.dto import DiagramError
from vellum.domain.model.values import Alignment, Direction, ElementKind, ViewKind

KEYWORDS = [
    name.strip("'")
    for name in VellumParser.literalNames
    if name.strip("'").replace("-", "").isalpha()
]

_LEXER_ERROR = "token recognition error at: "

_LITERAL = {name.strip("'"): i for i, name in enumerate(VellumParser.literalNames)}

_ATTRIBUTE_NAMES = {name for _, names in ATTRIBUTES.values() for name in names}
_VALUE_TOKENS = {VellumParser.STRING, VellumParser.HEX, VellumParser.NUMBER, VellumParser.ID}
_KINDS = [kind.value for kind in ElementKind]
_TOP_LEVEL_KINDS = [kind.value for kind in ElementKind if kind is not ElementKind.COMPONENT]
_TOP_LEVEL_KEYWORDS = [*_TOP_LEVEL_KINDS, "group", "theme", "view"]
# Every keyword that starts a statement or a line of a block.
_LINE_KEYWORDS = [*_TOP_LEVEL_KEYWORDS, "component", "hide"]
_STATEMENT_STARTS = {*(_LITERAL[word] for word in _LINE_KEYWORDS), VellumParser.ID, VellumParser.SOURCE, VellumParser.PLACED}
BLOCKS = {
    VellumParser.GroupDeclContext: "people, systems, placement and arrows can go inside a group",
    VellumParser.SystemDeclContext: "containers, placement and arrows can go inside a system",
    VellumParser.ContainerDeclContext: "components, placement and arrows can go inside a container",
    VellumParser.ViewDeclContext: "placement, hide and arrows can go inside a view",
}
_HELD_KEYWORDS = {
    VellumParser.GroupDeclContext: ["person", "system"],
    VellumParser.SystemDeclContext: ["container"],
    VellumParser.ContainerDeclContext: ["component"],
}
_PLACEMENT_KEYWORDS = [d.value for d in Direction] + [a.value for a in Alignment]
_HYPHENATED = [k for k in KEYWORDS if "-" in k]
_TOKEN_WORDS = {
    VellumParser.STRING: "a name in quotes",
    VellumParser.ID: "an element id",
    VellumParser.SOURCE: "an element id",
    VellumParser.SCOPE: "an element id",
    VellumParser.PLACED: "an element id",
    VellumParser.NUMBER: "a number",
    VellumParser.HEX: "a color",
}
_KEYWORD_TYPES = {_LITERAL[k] for k in KEYWORDS}
PLACEMENT_STARTS = {_LITERAL[k] for k in _PLACEMENT_KEYWORDS}
_DIRECTIONS = [Direction.RIGHT_OF, Direction.LEFT_OF, Direction.ABOVE, Direction.BELOW]
_IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_DECLARED_ID = re.compile(rf"\b(({'|'.join(_KINDS)})\s+[A-Za-z_]\w*|group)\s*$")
_SCOPED_VIEWS = {kind.value for kind in ViewKind if kind.scope_kind is not None}
_CURLY_QUOTES = "\u201c\u201d\u201e\u201f"


def previous_default(stream, token):
    index = token.tokenIndex - 1
    while index >= 0:
        previous = stream.get(index)
        if previous.channel == Token.DEFAULT_CHANNEL:
            return previous
        index -= 1
    return None


def next_default(stream, token):
    for index in range(token.tokenIndex + 1, len(stream.tokens)):
        following = stream.tokens[index]
        if following.channel == Token.DEFAULT_CHANNEL:
            return None if following.type == Token.EOF else following
    return None


def first_on_line(stream, token) -> bool:
    previous = previous_default(stream, token)
    return previous is None or previous.line != token.line


def _expected(recognizer, e) -> set[int]:
    tokens = e.getExpectedTokens() if e is not None and e.offendingState >= 0 else recognizer.getExpectedTokens()
    return set(tokens)


def _keywords_starting(recognizer, token) -> list[str]:
    """A placement keyword fits where a person or container goes on, on its line or an
    indented one."""
    blocks = _open_blocks(recognizer)
    if blocks:
        held = _HELD_KEYWORDS.get(type(blocks[0]), [])
        same_line = not first_on_line(recognizer.getTokenStream(), token)
        return [*held, *_PLACEMENT_KEYWORDS] if same_line else held
    words = list(_TOP_LEVEL_KEYWORDS)
    diagram = _enclosing(recognizer, VellumParser.DiagramContext)
    statements = diagram.statement() if diagram is not None else []
    if len(statements) >= 2 and token.column > 0:
        previous = statements[-2]
        if previous.personDecl() is not None or previous.containerDecl() is not None:
            words += _PLACEMENT_KEYWORDS
    return words


def _misspelled_keyword(recognizer, offending, e):
    """The token, ``offending`` or the id the statement started with, and its keyword."""
    if offending is None or not hasattr(recognizer, "getTokenStream"):
        return None
    if isinstance(e, FailedPredicateException):
        return None
    expected = _expected(recognizer, e)
    if offending.type == VellumParser.ID and not isinstance(recognizer._ctx, VellumParser.ViewLineContext):
        keyword = suggest(offending.text, [k for k in KEYWORDS if _LITERAL[k] in expected])
        if keyword is not None:
            return offending, keyword
    statement = recognizer._ctx
    if isinstance(statement, (VellumParser.SystemDeclContext, VellumParser.GroupDeclContext)):
        # Its last person or container goes on.
        if offending.type == VellumParser.ID and not first_on_line(recognizer.getTokenStream(), offending):
            keyword = suggest(offending.text, _PLACEMENT_KEYWORDS)
            if keyword is not None:
                return offending, keyword
    if isinstance(statement, VellumParser.ViewLineContext):
        if offending.type == VellumParser.ID and offending.line == statement.start.line:
            keyword = suggest(offending.text, _PLACEMENT_KEYWORDS)
            if keyword is not None:
                return offending, keyword
        hide = suggest(statement.start.text, ["hide"])
        if hide is not None and offending.type == VellumParser.ID:
            return statement.start, hide
        return None
    if isinstance(statement, VellumParser.RelationshipDeclContext) and expected == {_LITERAL["->"]}:
        source = statement.start
        keyword = suggest(source.text, _keywords_starting(recognizer, source))
        if keyword is not None:
            return source, keyword
    return None


def _before_eof(recognizer, offending):
    if offending is None or offending.type != Token.EOF or offending.tokenIndex == 0:
        return None
    if not hasattr(recognizer, "getTokenStream"):
        return None
    return previous_default(recognizer.getTokenStream(), offending)


def _missing_before(recognizer, offending, message: str):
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
    """An attribute's '=' takes its name with it."""
    previous = previous_default(stream, token)
    if previous is None:
        return ""
    if previous.text == "=":
        name = previous_default(stream, previous)
        return f"{name.text}=" if name is not None else "="
    return previous.text


def _open_blocks(recognizer) -> list:
    """Innermost first."""
    blocks = []
    ctx = recognizer._ctx
    while ctx is not None:
        if type(ctx) in BLOCKS and ctx.getToken(_LITERAL["{"], 0) is not None:
            blocks.append(ctx)
        ctx = ctx.parentCtx
    return blocks


def _block_word(block) -> str:
    return type(block).__name__.removesuffix("DeclContext").lower()


def _block_name(block) -> str:
    if isinstance(block, VellumParser.ViewDeclContext):
        kind = block.viewKind().kind
        words = ["view", kind.text if kind is not None else None, block.SCOPE()]
        return f"'{' '.join(str(word) for word in words if word is not None)}'"
    if isinstance(block, VellumParser.GroupDeclContext):
        return f"group {block.STRING()}"
    word = _block_word(block)
    return f"{word} '{block.ID()}'" if block.ID() is not None else f"the {word}"


def _closes_too_few(recognizer, token, blocks: list) -> bool:
    return recognizer._errHandler.closing_braces_from(token) < len(blocks)


def leaves_block_open(recognizer, token) -> bool:
    blocks = _open_blocks(recognizer)
    return (
        bool(blocks)
        and token.type in _STATEMENT_STARTS
        and _closes_too_few(recognizer, token, blocks)
        and _meant(recognizer, token, None) is None
        and _misspelled_keyword(recognizer, token, None) is None
    )


def _token_word(token_type: int, relationship: bool) -> str:
    if token_type == VellumParser.STRING and relationship:
        return "a description in quotes"
    if token_type in _TOKEN_WORDS:
        return _TOKEN_WORDS[token_type]
    literal = VellumParser.literalNames[token_type]
    return literal.strip("'") if token_type in _KEYWORD_TYPES else literal


def expected_words(token_types: set[int], relationship: bool = False) -> str:
    return either(sorted({_token_word(t, relationship) for t in token_types}))


def _shown(token) -> str:
    return "end of input" if token.type == Token.EOF else f"'{token.text}'"


def _plain(recognizer, offending, e) -> str:
    stream = recognizer.getTokenStream()
    at_end = offending.type == Token.EOF
    after = _after(stream, offending)
    if isinstance(e, NoViableAltException):
        if isinstance(recognizer._ctx, VellumParser.PlacementContext):
            return f"expected a number or a placement after '{after}'"
        if isinstance(recognizer._ctx, VellumParser.ViewLineContext):
            start = recognizer._ctx.start
            if start.text in _ATTRIBUTE_NAMES and not first_on_line(stream, start):
                return f"missing '=' after '{start.text}'"
            return f"expected a placement or '->' after '{after}'"
        return f"unexpected {_shown(offending)}"
    expected = _expected(recognizer, e) - {Token.EOF}
    blocks = _open_blocks(recognizer)
    if blocks and _LITERAL["}"] in expected:
        starts = offending.type in _STATEMENT_STARTS
        if at_end or (starts and _closes_too_few(recognizer, offending, blocks)):
            return f"missing '}}' to close {_block_name(blocks[0])}"
        if starts:
            return f"only {BLOCKS[type(blocks[0])]}"
        return f"unexpected {_shown(offending)}"
    relationship = _enclosing(recognizer, VellumParser.RelationshipDeclContext) is not None
    if isinstance(recognizer._ctx, VellumParser.GroupDeclContext):
        if expected == {VellumParser.STRING} and offending.type == VellumParser.ID:
            return f'expected a name in quotes, e.g. "{offending.text}"'
        if expected == {_LITERAL["{"]}:
            if next_default(stream, offending) is not None and next_default(stream, offending).text == "=":
                return "a group takes no attributes"
            return f"expected '{{' after {after}"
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
        line_ended = at_end or offending.type in (VellumParser.SOURCE, VellumParser.PLACED)
        if after in _ATTRIBUTE_NAMES and (line_ended or offending.type in _VALUE_TOKENS):
            return f"missing '=' after '{after}'"
        return f"expected '->' after '{after}'"
    if isinstance(recognizer._ctx, VellumParser.ThemeKindContext):
        return f"expected {either(_KINDS)} after 'theme'"
    if isinstance(recognizer._ctx, VellumParser.ViewKindContext):
        return f"expected {either(kind.value for kind in ViewKind)} after 'view'"
    if isinstance(recognizer._ctx, VellumParser.DiagramContext) or not expected:
        return f"unexpected {_shown(offending)}"
    words = expected_words(expected, relationship)
    if at_end:
        return f"expected {words} after '{after}'"
    return f"unexpected {_shown(offending)}; expected {words}"


def _meant(recognizer, offending, e):
    """When the likely cause is known: the message, the token to report it at and a hint."""
    scope = _view_as_scope(recognizer, offending)
    if scope is not None:
        return "'view' is a keyword", scope, None
    unit = _unit(recognizer, offending)
    if unit is not None:
        return unit
    if offending is None or offending.type == Token.EOF or not hasattr(recognizer, "getTokenStream"):
        return None
    stream = recognizer.getTokenStream()
    expected = _expected(recognizer, e)
    previous = previous_default(stream, offending)
    following = next_default(stream, offending)
    same_line = previous is not None and previous.line == offending.line
    keyword = _keyword_as_id(recognizer, offending, previous, following)
    if keyword is not None:
        return f"'{keyword.text}' is a keyword", keyword, None
    in_view = _in_view(recognizer, offending, previous)
    if in_view is not None:
        return in_view
    if same_line:
        header = _after_view_header(stream, offending, previous)
        if header is not None:
            return header
    if expected == {VellumParser.ID} and same_line:
        named = following is not None and following.type == VellumParser.STRING
        if offending.type in _KEYWORD_TYPES and (named or offending.text in _LINE_KEYWORDS):
            return f"'{offending.text}' is a keyword", offending, None
        if offending.type == VellumParser.STRING and _IDENTIFIER.fullmatch(offending.text[1:-1]):
            hint = f"write {offending.text[1:-1]} without quotes"
            return _plain(recognizer, offending, e), offending, hint
    statement = recognizer._ctx
    if lacks_opening_brace(recognizer, offending):
        first = statement.start if isinstance(statement, VellumParser.RelationshipDeclContext) else offending
        return f"expected '{{' before '{first.text}'", first, None
    if isinstance(statement, VellumParser.RelationshipDeclContext) and expected == {_LITERAL["->"]}:
        source = statement.start
        if first_on_line(stream, source) and offending.type in PLACEMENT_STARTS and same_line:
            return "placement goes on a declaration or inside a group, system, container or view", offending, None
        attribute = source.text in _ATTRIBUTE_NAMES
        if offending.type == VellumParser.STRING and previous is source and not attribute:
            return f"expected {either(_TOP_LEVEL_KINDS)} before '{source.text}'", source, None
        closed = _closed_before(recognizer, source)
        if offending.type == _LITERAL["="] and closed is not None:
            return f"attributes of {closed} go before '{{'", source, None
    closed = _closed_before(recognizer, offending)
    if closed is not None and offending.type in PLACEMENT_STARTS:
        return f"placement of {closed} goes before '{{'", offending, None
    if closed is not None and following is not None and following.type == _LITERAL["="]:
        return f"attributes of {closed} go before '{{'", offending, None
    if isinstance(statement, VellumParser.DiagramContext):
        if offending.type == _LITERAL["component"]:
            return "a component goes inside a container", offending, None
        if offending.type == _LITERAL["hide"]:
            return "hide goes inside a view", offending, None
    if offending.type == _LITERAL["="] and _LITERAL["="] not in expected:
        return "expected an attribute name before '='", offending, None
    after_placement = previous is not None and previous.text in _PLACEMENT_KEYWORDS
    if offending.type == _LITERAL["gap"] and _LITERAL["gap"] not in expected and not after_placement:
        directions = either(d.value for d in _DIRECTIONS)
        return f"'gap' must follow {directions}", offending, None
    return None


def _follows_bare_view(recognizer, token) -> bool:
    diagram = _enclosing(recognizer, VellumParser.DiagramContext)
    previous = previous_default(recognizer.getTokenStream(), token)
    for statement in reversed(diagram.children or []):
        if not isinstance(statement, VellumParser.StatementContext):
            return False
        if statement.start.tokenIndex >= token.tokenIndex:
            continue
        view = statement.viewDecl()
        return (
            view is not None
            and view.getToken(_LITERAL["{"], 0) is None
            and view.stop is not None
            and view.stop.tokenIndex == previous.tokenIndex
        )
    return False


def lacks_opening_brace(recognizer, token) -> bool:
    """``token`` is on the first line of a view whose '{' is missing."""
    ctx = recognizer._ctx
    if isinstance(ctx, VellumParser.RelationshipDeclContext):
        return token.type in PLACEMENT_STARTS and _follows_bare_view(recognizer, ctx.start)
    return (
        isinstance(ctx, VellumParser.DiagramContext)
        and token.type == _LITERAL["hide"]
        and _follows_bare_view(recognizer, token)
    )


def _keyword_as_id(recognizer, offending, previous, following):
    stream = recognizer.getTokenStream()
    lines_of_ids = {_LITERAL["->"], *PLACEMENT_STARTS}
    blocks = _open_blocks(recognizer)
    in_view = bool(blocks) and isinstance(blocks[0], VellumParser.ViewDeclContext)
    continues = lines_of_ids if in_view else {_LITERAL["->"]}
    for token, after in ((offending, following), (previous, offending)):
        if (
            token is not None
            and after is not None
            and token.type in _KEYWORD_TYPES
            and after.type in continues
            and token.line == after.line
            and (first_on_line(stream, token) or (in_view and token.text in _LINE_KEYWORDS))
            and (in_view or token.text in _LINE_KEYWORDS)
            and token.type not in PLACEMENT_STARTS
        ):
            return token
    return None


def _unit(recognizer, offending):
    """The unit of ``gap=20px`` may read as the start of an arrow. Returns what ``_meant`` does."""
    ctx = getattr(recognizer, "_ctx", None)
    if offending is None or ctx is None:
        return None
    starts = isinstance(ctx, (VellumParser.RelationshipDeclContext, VellumParser.ViewLineContext))
    for token in (offending, ctx.start) if starts else (offending,):
        number = previous_default(recognizer.getTokenStream(), token)
        if (
            token.type == VellumParser.ID
            and number is not None
            and number.type == VellumParser.NUMBER
            and token.start == number.stop + 1
        ):
            return "a number takes no unit", token, f"write {number.text}"
    return None


def _view_as_scope(recognizer, offending):
    """``view KIND view`` reads as a statement without a kind."""
    if offending is None or not isinstance(getattr(recognizer, "_ctx", None), VellumParser.ViewKindContext):
        return None
    stream = recognizer.getTokenStream()
    scope = previous_default(stream, offending)
    kind = previous_default(stream, scope)
    first = previous_default(stream, kind) if kind is not None else None
    if first is None or first.type != _LITERAL["view"] or first.line != scope.line:
        return None
    return scope if kind.text in _SCOPED_VIEWS else None


def _in_view(recognizer, offending, previous):
    """Returns what ``_meant`` does."""
    stream = recognizer.getTokenStream()
    blocks = _open_blocks(recognizer)
    if not blocks or not isinstance(blocks[0], VellumParser.ViewDeclContext):
        return None
    statement = recognizer._ctx
    if isinstance(statement, VellumParser.ViewDeclContext) and offending.type in PLACEMENT_STARTS:
        return f"expected an element id before '{offending.text}'", offending, None
    if not isinstance(statement, VellumParser.ViewLineContext):
        return None
    start = statement.start
    before = previous_default(stream, start)
    if offending.type == _LITERAL["="] and previous is start:
        if start.text in VIEW_SIDES:
            return f"'{start.text}' goes on an arrow, a -> b", start, None
        if start.text in _ATTRIBUTE_NAMES:
            return f"'{start.text}' goes on the declaration, not in a view", start, None
    hide = previous_default(stream, before) if before is not None else None
    if hide is not None and hide.type == _LITERAL["hide"] and hide.line == start.line:
        return "hide takes one element id", start, f"write hide {start.text} on its own line"
    return None


def _after_view_header(stream, offending, previous):
    """Returns what ``_meant`` does."""
    words = [offending, previous]
    while len(words) < 5 and words[-1] is not None and words[-1].line == offending.line:
        words.append(previous_default(stream, words[-1]))
    line = [w for w in reversed(words) if w is not None and w.line == offending.line]
    if line[0].type != _LITERAL["view"]:
        return None
    if len(line) == 3:
        if offending.type in _KEYWORD_TYPES:
            return f"'{offending.text}' is a keyword", offending, None
        if offending.type == VellumParser.STRING and previous.text != ViewKind.LANDSCAPE.value:
            name = offending.text[1:-1]
            hint = f"write {name} without quotes" if _IDENTIFIER.fullmatch(name) else None
            return f"expected an element id after '{previous.text}'", offending, hint
    if len(line) >= 4 and line[2].type == VellumParser.SCOPE and line[3].type == VellumParser.ID:
        return "a view takes one scope", line[3], None
    return None


def _closed_before(recognizer, token) -> str | None:
    previous = previous_default(recognizer.getTokenStream(), token)
    if previous is None or previous.type != _LITERAL["}"]:
        return None
    ctx = recognizer._ctx
    while ctx is not None:
        for child in reversed(ctx.children or []):
            if isinstance(child, VellumParser.StatementContext):
                child = child.systemDecl() or child.containerDecl()
            if isinstance(child, (VellumParser.SystemDeclContext, VellumParser.ContainerDeclContext)):
                if child.stop is not None and child.stop.tokenIndex == previous.tokenIndex:
                    return _block_name(child)
                if child.stop is not None and child.stop.tokenIndex < previous.tokenIndex:
                    break
        ctx = ctx.parentCtx
    return None


def _lexer_message(
    source: str, line: int, column: int, msg: str
) -> tuple[str, str | None, int, int]:
    """Returns the message, suggestion, column and length."""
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
    if char == ":" and re.search(r"\b[xy]$", text[:column]):
        # Older files have coordinates.
        message = f"'{text[column - 1]}:' is not a placement; use right-of, left-of, above, below or an align- word"
        return message, None, column - 1, 2
    if char == "'" and _DECLARED_ID.search(text[:column]):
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
