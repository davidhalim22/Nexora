"""errors.py - the error types of Nexora.

What this file does:
    Defines one error class for each compiler stage (lexer, parser, semantic,
    runtime). Every error remembers WHERE it happened (line and column), so the
    user gets messages like "parser error at line 3, column 16: ...".

Used by: every stage. Each stage raises its own error class; pipeline.py
catches them and reports them.
"""


class NexoraError(Exception):
    """Base class for all Nexora errors. Other error classes inherit from it."""

    stage = "error"   # which compiler stage raised the error (set by each subclass)

    def __init__(self, message, line=0, column=0):
        """Create an error with a message and the source position where it happened."""
        super().__init__(message)
        self.message = message
        self.line = line
        self.column = column

    def to_dict(self):
        """Turn the error into a plain dictionary so it can be sent as JSON to the web page."""
        return {
            "stage": self.stage,
            "message": self.message,
            "line": self.line,
            "column": self.column,
        }

    def __str__(self):
        """Return a readable one-line description, e.g. "[parser] line 3, column 16: ..."."""
        return f"[{self.stage}] line {self.line}, column {self.column}: {self.message}"


class LexerError(NexoraError):
    """Stage 1 error: bad characters, bad numbers, unterminated strings."""
    stage = "lexer"


class ParserError(NexoraError):
    """Stage 2 error: the tokens do not follow the grammar (e.g. a missing `then`)."""
    stage = "parser"


class SemanticError(NexoraError):
    """Stage 3 error: the program is well-formed but makes no sense (e.g. a type mismatch)."""
    stage = "semantic"


class NexoraRuntimeError(NexoraError):
    """Stage 4 error: something goes wrong while the program runs (e.g. division by zero)."""
    stage = "runtime"