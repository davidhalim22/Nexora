"""lexer.py - STAGE 1: lexical analysis (the scanner).

What this file does:
    Reads the program text one character at a time and groups the characters
    into tokens. For example the text `make x = 5` becomes the tokens
    MAKE, IDENT(x), ASSIGN, NUMBER(5). Whitespace and comments are skipped.
    It reports lexical errors: illegal characters, bad numbers, unterminated
    strings.

How it works: a single left-to-right pass with at most two characters of
lookahead. Each branch in tokenize() is one "state" of the equivalent DFA
(whitespace, comment, number, string, word, operator).

Complexity: time O(n), space O(n) for n characters of source code.

Input : the source code as a string.
Output: a list of Token objects ending with an EOF token (see tokens.py).
"""
import string

from .errors import LexerError
from .tokens import Token, KEYWORDS, SINGLE_CHAR, DOUBLE_CHAR

DIGITS = string.digits                    # "0123456789"
ID_START = string.ascii_letters + "_"     # characters a name may START with
ID_PART = ID_START + DIGITS               # characters a name may CONTINUE with
ESCAPES = {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}   # \n \t \" \\ inside strings


class Lexer:
    """Turns a source-code string into a list of tokens."""

    def __init__(self, source):
        """Remember the source text and start at the first character (line 1, column 1)."""
        self.src = source
        self.pos = 0        # index of the character we are looking at
        self.line = 1       # current line number
        self.col = 1        # current column number
        self.tokens = []    # the tokens found so far

    def peek(self, offset=0):
        """Look at a character WITHOUT consuming it ("" if past the end of the text).

        peek() is the current character, peek(1) is the next one (lookahead).
        """
        i = self.pos + offset
        return self.src[i] if i < len(self.src) else ""

    def advance(self):
        """Consume one character: return it and move forward, updating line and column."""
        ch = self.src[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return ch

    def add(self, type_, lexeme, value, line, col):
        """Create a Token and append it to the result list."""
        self.tokens.append(Token(type_, lexeme, value, line, col))

    def tokenize(self):
        """Main loop: scan the whole source and return the list of tokens.

        Looks at the current character and decides which kind of token starts
        here: whitespace (skip), comment (skip), newline, number, string,
        word (name or keyword) or operator. Finishes by adding an EOF token.
        """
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
        """Read a number such as 42 or 3.14 and add a NUMBER token.

        Pattern: [0-9]+(\\.[0-9]+)?  A number directly followed by a letter
        (like 12abc) is a lexical error.
        """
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
        """Read a text value in double quotes and add a STRING token.

        Understands the escapes \\n, \\t, \\" and \\\\. A missing closing quote
        (end of line or end of file) or an unknown escape is a lexical error.
        """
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
        """Read a name or keyword and add an IDENT token or a keyword token.

        Pattern: [a-zA-Z_][a-zA-Z0-9_]*  If the word is in KEYWORDS (e.g. `make`)
        it becomes a keyword token (MAKE); otherwise it is an IDENT.
        """
        line, col, start = self.line, self.col, self.pos
        while self.peek() and self.peek() in ID_PART:
            self.advance()
        text = self.src[start:self.pos]
        if text in KEYWORDS:
            self.add(text.upper(), text, None, line, col)
        else:
            self.add("IDENT", text, text, line, col)

    def operator(self):
        """Read an operator or symbol such as + ** <= ( , and add its token.

        Two-character symbols are tried first (so <= is one token). Anything
        that is not a known symbol is an "Illegal character" lexical error.
        """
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