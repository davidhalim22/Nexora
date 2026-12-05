class NexoraError(Exception):
    stage = "error"

    def __init__(self, message, line=0, column=0):
        super().__init__(message)
        self.message = message
        self.line = line
        self.column = column

    def to_dict(self):
        return {
            "stage": self.stage,
            "message": self.message,
            "line": self.line,
            "column": self.column,
        }

    def __str__(self):
        return f"[{self.stage}] line {self.line}, column {self.column}: {self.message}"


class LexerError(NexoraError):
    stage = "lexer"


class ParserError(NexoraError):
    stage = "parser"


class SemanticError(NexoraError):
    stage = "semantic"


class NexoraRuntimeError(NexoraError):
    stage = "runtime"