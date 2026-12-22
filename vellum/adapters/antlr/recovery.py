"""Statement-level error recovery: after a syntax error the parser skips to the
next line that starts a statement, and only the first error of each statement
is kept, so every broken statement is reported once and nothing cascades."""

from __future__ import annotations

from bisect import bisect_right

from antlr4 import Token
from antlr4.atn.ATNState import ATNState
from antlr4.error.ErrorStrategy import DefaultErrorStrategy
from antlr4.error.Errors import FailedPredicateException

from vellum.adapters.antlr.errors import (
    BLOCKS,
    PLACEMENT_STARTS,
    first_on_line,
    lacks_opening_brace,
    leaves_block_open,
    next_default,
    previous_default,
)
from vellum.adapters.antlr.generated.VellumParser import VellumParser
from vellum.application.dto import DiagramError
from vellum.application.snippets import line_offsets, snippet

_LITERAL = {name.strip("'"): i for i, name in enumerate(VellumParser.literalNames)}
_KEYWORD_STARTS = {
    VellumParser.SOURCE,
    *(_LITERAL[word] for word in ("theme", "person", "container", "component", "system", "group", "view", "hide", "}")),
}
# Statements that end a skipped block whose '}' is missing.
_BLOCK_ENDS = {_LITERAL[word] for word in ("theme", "person", "container", "system", "group", "view")}
# Statements that are also checked outside the block they are written in.
_HELD = {_LITERAL[word] for word in ("container", "person", "system")}
_LOOPS = (ATNState.STAR_LOOP_BACK, ATNState.PLUS_LOOP_BACK, ATNState.STAR_LOOP_ENTRY)


def _starts_statement(stream, token) -> bool:
    """Whether ``token`` opens a statement: it is the first token on its line
    and is a statement keyword, '}', or an id not followed by '=' (a
    relationship, or a misspelt keyword; a property line starts ``name=``).
    ``stream`` must be filled."""
    if not first_on_line(stream, token):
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


def mark_view_lines(stream) -> None:
    """Retype the id of a view's ``ID placement`` line as a SOURCE when the line
    before lacks its last id, which would otherwise take it. The recovery gives
    its type back. ``stream`` must be filled."""
    tokens = [t for t in stream.tokens if t.channel == Token.DEFAULT_CHANNEL]
    lacks_id = {_LITERAL["->"], _LITERAL["hide"], *(PLACEMENT_STARTS - {VellumParser.AXIS})}
    in_view = view_ahead = False
    for previous, token, following in zip(tokens, tokens[1:], tokens[2:]):
        if token.type == _LITERAL["{"]:
            in_view, view_ahead = view_ahead, False
        elif token.type == _LITERAL["}"]:
            in_view = False
        elif token.type in _BLOCK_ENDS or previous.type == _LITERAL["view"]:
            view_ahead = _LITERAL["view"] in (previous.type, token.type)
        elif (
            in_view
            and token.type == VellumParser.ID
            and previous.type in lacks_id
            and previous.line < token.line == following.line
            and following.type in PLACEMENT_STARTS
        ):
            token.type = VellumParser.SOURCE


def _unmark_view_line(stream) -> None:
    token = stream.LT(1)
    if token.type == VellumParser.SOURCE and stream.LA(2) in PLACEMENT_STARTS:
        token.type = VellumParser.ID


class StatementRecovery(DefaultErrorStrategy):
    def __init__(self, lexer_errors: list[DiagramError], stream) -> None:
        super().__init__()
        self.lexer_errors = lexer_errors
        self._closing_braces: list[int] | None = None
        self._stream = stream
        self._unclosed_before: int | None = None

    def closing_braces_from(self, token) -> int:
        """How many '}' from ``token`` on close a '{' before it."""
        if self._closing_braces is None:
            counts = [0]
            for other in reversed(self._stream.tokens):
                unmatched = counts[-1]
                if other.channel == Token.DEFAULT_CHANNEL:
                    if other.type == _LITERAL["}"]:
                        unmatched += 1
                    elif other.type == _LITERAL["{"]:
                        unmatched = max(unmatched - 1, 0)
                counts.append(unmatched)
            self._closing_braces = counts[::-1]
        return self._closing_braces[token.tokenIndex]

    def singleTokenDeletion(self, recognizer):  # noqa: N802
        stream = recognizer.getTokenStream()
        if _starts_statement(stream, stream.LT(1)):
            return None
        if stream.LA(2) != Token.EOF and _starts_statement(stream, stream.LT(2)):
            return None
        return super().singleTokenDeletion(recognizer)

    def singleTokenInsertion(self, recognizer):  # noqa: N802
        # A group that lacks both braces is one error, not one for each.
        if isinstance(recognizer._ctx, VellumParser.GroupDeclContext):
            if not self.closing_braces_from(recognizer.getCurrentToken()):
                return False
        return super().singleTokenInsertion(recognizer)

    def recover(self, recognizer, e) -> None:
        stream = recognizer.getTokenStream()
        # A rule that failed on its first token would be tried on it again,
        # unless a predicate left that token to the next statement.
        failed_on_start = stream.LT(1).tokenIndex == recognizer._ctx.start.tokenIndex
        if lacks_opening_brace(recognizer, stream.LT(1)):
            self._drop_block(recognizer)
        in_header = _in_block_header(recognizer._ctx)
        if failed_on_start and not isinstance(e, FailedPredicateException):
            if not (in_header and stream.LA(1) == _LITERAL["{"]):
                self._drop(recognizer)
        self._skip(recognizer, to_block=in_header)
        if stream.LA(1) != Token.EOF and stream.LT(1).tokenIndex != self._unclosed_before:
            self.endErrorCondition(recognizer)

    def sync(self, recognizer) -> None:
        state = recognizer._interp.atn.states[recognizer.state]
        if state.stateType not in _LOOPS:
            super().sync(recognizer)
            return
        stream = recognizer.getTokenStream()
        if isinstance(recognizer._ctx, VellumParser.ViewDeclContext):
            _unmark_view_line(stream)
        expected = recognizer.atn.nextTokens(state)
        if stream.LA(1) in expected or Token.EPSILON in expected:
            return
        token = stream.LT(1)
        if not isinstance(recognizer._ctx, VellumParser.DiagramContext):
            if token.tokenIndex != self._unclosed_before and leaves_block_open(recognizer, token):
                self.reportUnwantedToken(recognizer)
                self._unclosed_before = token.tokenIndex
            if token.tokenIndex == self._unclosed_before:
                return
        if not self._unmatched_brace_after_an_error(recognizer):
            self.reportUnwantedToken(recognizer)
        if lacks_opening_brace(recognizer, token):
            self._drop_block(recognizer)
            if stream.LA(1) in expected:
                self.endErrorCondition(recognizer)
                return
        while stream.LA(1) != Token.EOF:
            self._drop(recognizer)
            self._skip(recognizer)
            if _after_broken_view(stream):
                self._drop_block(recognizer)
            if stream.LA(1) in expected:
                self.endErrorCondition(recognizer)
                return

    def _unmatched_brace_after_an_error(self, recognizer) -> bool:
        """A '}' outside any block after an earlier error most likely closes a
        block whose opening line is the broken one."""
        token = recognizer.getCurrentToken()
        if token.type != _LITERAL["}"] or not isinstance(recognizer._ctx, VellumParser.DiagramContext):
            return False
        position = (token.line, token.column + 1)
        return recognizer.getNumberOfSyntaxErrors() > 0 or any(
            _position(error) < position for error in self.lexer_errors
        )

    def _skip(self, recognizer, to_block: bool = False) -> None:
        """Skip to the next statement or, with ``to_block``, to a '{' before it."""
        stream = recognizer.getTokenStream()
        while stream.LA(1) != Token.EOF and not _starts_statement(stream, stream.LT(1)):
            if to_block and stream.LA(1) == _LITERAL["{"]:
                return
            self._drop(recognizer)

    def _drop(self, recognizer) -> None:
        """Skip one token, or a whole block if its lines would be errors outside
        it. Those of a system or a group are not, so a broken one's are still checked."""
        stream = recognizer.getTokenStream()
        whole = stream.LA(1) == _LITERAL["{"] and stream.LA(2) not in _HELD
        recognizer.consume()
        if whole:
            self._drop_block(recognizer)

    def _drop_block(self, recognizer) -> None:
        """Skip the rest of an open block and its '}', or to a statement that
        shows it has none."""
        stream = recognizer.getTokenStream()
        depth = 1
        while depth and stream.LA(1) != Token.EOF:
            token = stream.LT(1)
            if token.type in _BLOCK_ENDS and first_on_line(stream, token):
                return
            depth += {_LITERAL["{"]: 1, _LITERAL["}"]: -1}.get(token.type, 0)
            recognizer.consume()


def _after_broken_view(stream) -> bool:
    """Whether the next token starts a line of a view whose statement, on the
    line before, was broken where its '{' belongs."""
    token = stream.LT(1)
    if token.type != _LITERAL["hide"] and not (
        token.type == VellumParser.ID and stream.LA(2) in PLACEMENT_STARTS
    ):
        return False
    header = previous_default(stream, token)
    while header is not None and not first_on_line(stream, header):
        if header.type == _LITERAL["{"]:
            return False
        header = previous_default(stream, header)
    return header is not None and header.type == _LITERAL["view"]


def _in_block_header(ctx) -> bool:
    """Whether ``ctx`` is a part of a system, container or view before its '{'."""
    holder = ctx.parentCtx
    while holder is not None and type(holder) not in BLOCKS:
        holder = holder.parentCtx
    return type(ctx) not in BLOCKS and holder is not None and holder.getToken(_LITERAL["{"], 0) is None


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
        and first_on_line(stream, token)
        and not _after_equals(stream, token)
    ]


def _after_equals(stream, token) -> bool:
    previous = previous_default(stream, token)
    return previous is not None and previous.type == _LITERAL["="]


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
