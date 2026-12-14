"""tokens.py - the vocabulary of Nexora.

What this file does:
    Defines what a *token* is, and lists the fixed words and symbols that the
    language knows about. The Lexer (lexer.py) reads these tables to turn raw
    text into tokens; the Parser (parser.py) then reads those tokens.

Used by: lexer.py (builds tokens), parser.py and semantic.py (use KEYWORDS
for helpful hints).
"""
from dataclasses import dataclass
from typing import Any

# Reserved words of the language. They are lowercase only: "SHOW" is NOT a
# keyword, it is just an ordinary name. The lexer gives each keyword a token
# type in UPPERCASE (for example the word "make" becomes the type MAKE).
KEYWORDS = {
    "make", "show", "when", "then", "orwhen", "otherwise",
    "repeat", "times", "loop", "from", "to", "step", "while",
    "define", "give", "end", "and", "or", "not", "yes", "no",
}

# Symbols that are exactly ONE character long -> the token type they produce.
SINGLE_CHAR = {
    "+": "PLUS", "-": "MINUS", "*": "STAR", "/": "SLASH", "%": "PERCENT",
    "(": "LPAREN", ")": "RPAREN", "=": "ASSIGN", "<": "LT", ">": "GT",
    ",": "COMMA",
}

# Symbols that are TWO characters long. The lexer checks these first, so that
# "<=" is read as one token (LTE) and not as "<" followed by "=".
DOUBLE_CHAR = {"==": "EQ", "!=": "NEQ", "<=": "LTE", ">=": "GTE", "**": "POW"}


@dataclass(frozen=True)
class Token:
    """One meaningful piece of the program, e.g. the word `make` or the number `42`.

    frozen=True means a token can never be changed after it is created.
    """
    type: str       # the category, e.g. "NUMBER"; keywords use uppercase: "MAKE", "WHEN", ...
    lexeme: str     # the exact text found in the source code
    value: Any      # the converted value for NUMBER / STRING / IDENT, otherwise None
    line: int       # line number where the token starts (first line is 1)
    column: int     # column number where the token starts (first column is 1)

    def to_dict(self):
        """Turn the token into a plain dictionary so it can be sent as JSON to the web page."""
        return {
            "type": self.type,
            "lexeme": self.lexeme,
            "value": self.value,
            "line": self.line,
            "column": self.column,
        }