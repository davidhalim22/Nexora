from dataclasses import dataclass
from typing import Any

KEYWORDS = {
    "make", "show", "when", "then", "orwhen", "otherwise",
    "repeat", "times", "loop", "from", "to", "step", "while",
    "define", "give", "end", "and", "or", "not", "yes", "no",
}

SINGLE_CHAR = {
    "+": "PLUS", "-": "MINUS", "*": "STAR", "/": "SLASH", "%": "PERCENT",
    "(": "LPAREN", ")": "RPAREN", "=": "ASSIGN", "<": "LT", ">": "GT",
    ",": "COMMA",
}

DOUBLE_CHAR = {"==": "EQ", "!=": "NEQ", "<=": "LTE", ">=": "GTE", "**": "POW"}


@dataclass(frozen=True)
class Token:
    type: str       # keywords use their uppercase spelling: "MAKE", "WHEN", ...
    lexeme: str
    value: Any
    line: int
    column: int

    def to_dict(self):
        return {
            "type": self.type,
            "lexeme": self.lexeme,
            "value": self.value,
            "line": self.line,
            "column": self.column,
        }