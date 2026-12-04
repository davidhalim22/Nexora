"""Hand-written single-pass lexer for Nexora 2. Time O(n), space O(n)."""
import string

from .errors import LexerError
from .tokens import Token, KEYWORDS, SINGLE_CHAR, DOUBLE_CHAR

DIGITS = string.digits
ID_START = string.ascii_letters + "_"
ID_PART = ID_START + DIGITS
ESCAPES = {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}


class Lexer:
    def __init__(self, source):
        self.src = source
        self.pos = 0
        self.line = 1
        self.col = 1
        self.tokens = []

    def peek(self, offset=0):
        i = self.pos + offset
        return self.src[i] if i < len(self.src) else ""

    def advance(self):
        ch = self.src[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return ch

    def add(self, type_, lexeme, value, line, col):
        self.tokens.append(Token(type_, lexeme, value, line, col))

    def tokenize(self):
        while self.pos < len(self.src):
            ch = self.peek()
            if ch in " \t\r":
                self.advance()
            elif ch == "/" and self.peek(1) == "/":   # comment: skip to end of line
                while self.peek() not in ("", "\n"):
                    self.advance()
            elif ch == "\n":
                line, col = self.line, self.col
                self.advance()
                self.add("NEWLINE", "\\n", None, line, col)
            elif ch in DIGITS:
                self.number()
            elif ch == '"':
                self.string()
            elif ch in ID_START:
                self.word()
            else:
                self.operator()
        self.add("EOF", "", None, self.line, self.col)
        return self.tokens

    def number(self):
        line, col, start = self.line, self.col, self.pos
        while self.peek() and self.peek() in DIGITS:
            self.advance()
        is_float = False
        if self.peek() == "." and self.peek(1) and self.peek(1) in DIGITS:
            is_float = True
            self.advance()
            while self.peek() and self.peek() in DIGITS:
                self.advance()
        if self.peek() and self.peek() in ID_START:
            raise LexerError(
                f"Invalid number: '{self.src[start:self.pos + 1]}' mixes digits and letters",
                line, col)
        text = self.src[start:self.pos]
        self.add("NUMBER", text, float(text) if is_float else int(text), line, col)

    def string(self):
        line, col = self.line, self.col
        self.advance()                           # opening quote
        chars = []
        while True:
            ch = self.peek()
            if ch == "" or ch == "\n":
                raise LexerError("Unterminated string (missing closing quote)", line, col)
            if ch == '"':
                self.advance()
                break
            if ch == "\\":
                self.advance()
                esc = self.peek()
                if esc == "" or esc not in ESCAPES:
                    raise LexerError(f"Unknown escape sequence '\\{esc}'", self.line, self.col - 1)
                chars.append(ESCAPES[esc])
                self.advance()
            else:
                chars.append(self.advance())
        value = "".join(chars)
        self.add("STRING", '"' + value + '"', value, line, col)

    def word(self):
        line, col, start = self.line, self.col, self.pos
        while self.peek() and self.peek() in ID_PART:
            self.advance()
        text = self.src[start:self.pos]
        if text in KEYWORDS:
            self.add(text.upper(), text, None, line, col)
        else:
            self.add("IDENT", text, text, line, col)

    def operator(self):
        line, col = self.line, self.col
        two = self.peek() + self.peek(1)
        if two in DOUBLE_CHAR:
            self.advance(); self.advance()
            self.add(DOUBLE_CHAR[two], two, None, line, col)
            return
        ch = self.peek()
        if ch in SINGLE_CHAR:
            self.advance()
            self.add(SINGLE_CHAR[ch], ch, None, line, col)
            return
        hint = " (did you mean '!='?)" if ch == "!" else ""
        raise LexerError(f"Illegal character '{ch}'{hint}", line, col)