"""Statement-level error recovery: after a syntax error the parser skips to the
next line that starts a statement, and only the first error of each statement
is kept, so every broken statement is reported once and nothing cascades."""

from __future__ import annotations

from bisect import bisect_right

from antlr4 import Token
from antlr4.atn.ATNState import ATNState
from antlr4.error.ErrorStrategy import DefaultErrorStrategy
from antlr4.error.Errors import FailedPredicateException

from vellum.adapters.antlr.errors import next_default, previous_default
from vellum.adapters.antlr.generated.VellumParser import VellumParser
from vellum.application.dto import DiagramError
from vellum.application.snippets import line_offsets, snippet

_LITERAL = {name.strip("'"): i for i, name in enumerate(VellumParser.literalNames)}
_KEYWORD_STARTS = {
    VellumParser.SOURCE,
    *(_LITERAL[word] for word in ("theme", "person", "container", "component", "system", "view", "hide", "}")),
}
_LOOPS = (ATNState.STAR_LOOP_BACK, ATNState.PLUS_LOOP_BACK, ATNState.STAR_LOOP_ENTRY)


def _starts_statement(stream, token) -> bool:
    """Whether ``token`` opens a statement: it is the first token on its line
    and is a statement keyword, '}', or an id not followed by '=' (a
    relationship, or a misspelt keyword; a property line starts ``name=``).
    ``stream`` must be filled."""
    if not _first_on_line(stream, token):
        return False
    if token.type in _KEYWORD_STARTS:
        return True
    if token.type != VellumParser.ID:
        return False
    after = next_default(stream, token)
    return after is None or after.type != _LITERAL["="]


def mark_relationship_sources(stream) -> None:
    """Retype each id that starts a line and is followed by '->' as a SOURCE,
    which only a relationship accepts. ``stream`` must be filled."""
    tokens = [t for t in stream.tokens if t.channel == Token.DEFAULT_CHANNEL]
    arrow = _LITERAL["->"]
    for previous, token, following in zip([None, *tokens], tokens, tokens[1:]):
        if (
            token.type == VellumParser.ID
            and following.type == arrow
            and (previous is None or previous.line != token.line)
        ):
            token.type = VellumParser.SOURCE


def mark_view_scopes(stream) -> None:
    """Retype the id after ``view KIND``, all on one line, as a SCOPE.
    ``stream`` must be filled."""
    tokens = [t for t in stream.tokens if t.channel == Token.DEFAULT_CHANNEL]
    for view, kind, scope in zip(tokens, tokens[1:], tokens[2:]):
        if (
            view.type == _LITERAL["view"]
            and scope.type == VellumParser.ID
            and view.line == kind.line == scope.line
        ):
            scope.type = VellumParser.SCOPE


class StatementRecovery(DefaultErrorStrategy):
    def __init__(self, lexer_errors: list[DiagramError]) -> None:
        super().__init__()
        self.lexer_errors = lexer_errors

    def singleTokenDeletion(self, recognizer):  # noqa: N802
        stream = recognizer.getTokenStream()
        if _starts_statement(stream, stream.LT(1)):
            return None
        if stream.LA(2) != Token.EOF and _starts_statement(stream, stream.LT(2)):
            return None
        return super().singleTokenDeletion(recognizer)

    def recover(self, recognizer, e) -> None:
        stream = recognizer.getTokenStream()
        # A rule that failed on its first token would be tried on it again,
        # unless a predicate left that token to the next statement.
        failed_on_start = stream.LT(1).tokenIndex == recognizer._ctx.start.tokenIndex
        if failed_on_start and not isinstance(e, FailedPredicateException):
            recognizer.consume()
        self._skip(recognizer)
        if stream.LA(1) != Token.EOF:
            self.endErrorCondition(recognizer)

    def sync(self, recognizer) -> None:
        state = recognizer._interp.atn.states[recognizer.state]
        if state.stateType not in _LOOPS:
            super().sync(recognizer)
            return
        stream = recognizer.getTokenStream()
        expected = recognizer.atn.nextTokens(state)
        if stream.LA(1) in expected or Token.EPSILON in expected:
            return
        if not self._unmatched_brace_after_an_error(recognizer):
            self.reportUnwantedToken(recognizer)
        while stream.LA(1) != Token.EOF:
            recognizer.consume()
            self._skip(recognizer)
            if stream.LA(1) in expected:
                self.endErrorCondition(recognizer)
                return

    def _unmatched_brace_after_an_error(self, recognizer) -> bool:
        """A '}' outside any system after an earlier error most likely closes a
        system whose opening line is the broken one."""
        token = recognizer.getCurrentToken()
        if token.type != _LITERAL["}"] or not isinstance(recognizer._ctx, VellumParser.DiagramContext):
            return False
        position = (token.line, token.column + 1)
        return recognizer.getNumberOfSyntaxErrors() > 0 or any(
            _position(error) < position for error in self.lexer_errors
        )

    def _skip(self, recognizer) -> None:
        stream = recognizer.getTokenStream()
        while stream.LA(1) != Token.EOF and not _starts_statement(stream, stream.LT(1)):
            recognizer.consume()


def _foreign_comment_end(source: str, at: int) -> int | None:
    """Where a comment in another language's syntax that starts at ``at`` ends:
    a '/* */' block, or a '#' line. None if no such comment starts there."""
    line_end = source.find("\n", at)
    line_end = len(source) if line_end < 0 else line_end
    if source.startswith("/*", at):
        close = source.find("*/", at + 2)
        return close + 2 if close >= 0 else line_end
    line_start = source.rfind("\n", 0, at) + 1
    if source[at] == "#" and not source[line_start:at].strip():
        return line_end
    return None


def _hash_words(source: str, stream) -> list[DiagramError]:
    """A '#' comment whose first word lexes as a color, '#todo', at the start
    of a line that does not continue an attribute's '='."""
    return [
        DiagramError(
            "unexpected character '#'",
            token.line,
            token.column + 1,
            snippet(source, token.line, token.column + 1, 1),
            "//",
            1,
        )
        for token in stream.tokens
        if token.type == VellumParser.HEX
        and _first_on_line(stream, token)
        and not _after_equals(stream, token)
    ]


def _after_equals(stream, token) -> bool:
    previous = previous_default(stream, token)
    return previous is not None and previous.type == _LITERAL["="]


def _first_on_line(stream, token) -> bool:
    previous = previous_default(stream, token)
    return previous is None or previous.line != token.line


def hide_foreign_comments(
    source: str, lexer_errors: list[DiagramError], stream
) -> tuple[list[DiagramError], list[tuple[int, int]]]:
    """Move a '#' or '/* */' comment's tokens off the default channel, so the
    parser reads past it, and keep only the comment's first lexer error.
    Returns the errors kept and the position of each comment. ``stream`` must
    be filled."""
    offsets = line_offsets(source)
    spans: list[tuple[int, int]] = []
    kept: list[DiagramError] = []
    comments: list[tuple[int, int]] = []
    for error in sorted([*lexer_errors, *_hash_words(source, stream)], key=_position):
        at = offsets[error.line - 1] + error.col - 1
        if spans and at < spans[-1][1]:
            continue
        end = _foreign_comment_end(source, at)
        if end is None:
            kept.append(error)
            continue
        spans.append((at, end))
        if not comments or comments[-1][0] != error.line:
            kept.append(error)
            comments.append(_position(error))
    if spans:
        span = iter(spans)
        start, end = next(span)
        for token in stream.tokens:
            while token.start >= end:
                start, end = next(span, (len(source) + 1, len(source) + 1))
            if start <= token.start:
                token.channel = Token.HIDDEN_CHANNEL
        stream.seek(0)
    return kept, comments


def one_per_statement(
    lexer_errors: list[DiagramError],
    parser_errors: list[DiagramError],
    stream,
    comments: list[tuple[int, int]] = (),
) -> list[DiagramError]:
    """One error per statement or foreign comment, in source order: its first
    lexer error, since the parser trips over what the lexer dropped, else its
    first parser error."""
    starts = [
        (token.line, token.column + 1)
        for token in stream.tokens
        if token.type != Token.EOF and token.channel == Token.DEFAULT_CHANNEL and _starts_statement(stream, token)
    ]
    starts = sorted([*starts, *comments])
    kept: dict[int, DiagramError] = {}
    for errors in (lexer_errors, parser_errors):
        for error in sorted(errors, key=_position):
            kept.setdefault(bisect_right(starts, _position(error)), error)
    return sorted(kept.values(), key=_position)


def _position(error: DiagramError) -> tuple[int, int]:
    return error.line, error.col
