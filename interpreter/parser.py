"""Recursive-descent parser for Nexora 2 (LL(1), one token of lookahead).

EBNF  ( { } = repeat, [ ] = optional, EOL = one or more newlines or EOF ):

    program     = { statement } EOF
    statement   = make | show | when | repeat | loop | while
                | define | give | call
    make        = "make" IDENT "=" expr EOL
    show        = "show" expr { "," expr } EOL
    when        = "when" expr "then" EOL block
                  { "orwhen" expr "then" EOL block }
                  [ "otherwise" EOL block ] "end" EOL
    repeat      = "repeat" expr "times" EOL block "end" EOL
    loop        = "loop" IDENT "from" expr "to" expr [ "step" expr ] EOL block "end" EOL
    while       = "while" expr EOL block "end" EOL
    define      = "define" IDENT "(" [ params ] ")" EOL block "end" EOL
    give        = "give" expr EOL
    call        = IDENT "(" [ args ] ")" EOL
    block       = { statement }
    params      = IDENT { "," IDENT }
    args        = expr { "," expr }

    expr        = or_expr
    or_expr     = and_expr { "or" and_expr }
    and_expr    = not_expr { "and" not_expr }
    not_expr    = "not" not_expr | comparison
    comparison  = arith [ ("==" | "!=" | "<" | "<=" | ">" | ">=") arith ]
    arith       = term { ("+" | "-") term }
    term        = unary { ("*" | "/" | "%") unary }
    unary       = "-" unary | power
    power       = primary [ "**" unary ]          (right-associative)
    primary     = NUMBER | STRING | "yes" | "no"
                | IDENT [ "(" [ args ] ")" ]      (left-factored: variable or call)
                | "(" expr ")"

No left recursion and no common prefixes, so no backtracking is needed.
"""
from . import nodes as ast
from .errors import ParserError
from .tokens import KEYWORDS

COMPARE_OPS = {"EQ": "==", "NEQ": "!=", "LT": "<", "LTE": "<=", "GT": ">", "GTE": ">="}
WHEN_STOP = ("ORWHEN", "OTHERWISE", "END")


def describe(tok):
    if tok.type == "NEWLINE":
        return "end of line"
    if tok.type == "EOF":
        return "end of file"
    return f"'{tok.lexeme}'"


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    # ---- helpers ----
    @property
    def cur(self):
        return self.tokens[self.pos]

    def check(self, *types):
        return self.cur.type in types

    def advance(self):
        tok = self.cur
        if tok.type != "EOF":
            self.pos += 1
        return tok

    def error(self, message, tok=None):
        tok = tok or self.cur
        raise ParserError(message, tok.line, tok.column)

    def expect(self, type_, message):
        if not self.check(type_):
            self.error(f"{message}, found {describe(self.cur)}")
        return self.advance()

    def skip_newlines(self):
        while self.check("NEWLINE"):
            self.advance()

    def end_of_line(self, context):
        if self.check("EOF"):
            return
        if not self.check("NEWLINE"):
            self.error(f"Expected end of line {context}, found {describe(self.cur)}")
        self.skip_newlines()

    def expect_end(self, what, opener):
        if not self.check("END"):
            self.error(f"Missing 'end' to close '{what}' started at line {opener.line}; "
                       f"found {describe(self.cur)}")
        self.advance()
        self.end_of_line(f"after 'end' of {what}")

    # ---- statements ----
    def parse(self):
        return ast.Program(self.block(stop=()))

    def block(self, stop):
        stmts = []
        while True:
            self.skip_newlines()
            if self.check("EOF", *stop):
                return stmts
            stmts.append(self.statement())

    def statement(self):
        tok = self.cur
        handlers = {
            "MAKE": self.make_stmt, "SHOW": self.show_stmt, "WHEN": self.when_stmt,
            "REPEAT": self.repeat_stmt, "LOOP": self.loop_stmt, "WHILE": self.while_stmt,
            "DEFINE": self.define_stmt, "GIVE": self.give_stmt, "IDENT": self.call_stmt,
        }
        if tok.type in handlers:
            return handlers[tok.type]()
        self.error(f"Unexpected {describe(tok)}; a statement must start with make, show, "
                   f"when, repeat, loop, while, define, give or a function call")

    def make_stmt(self):
        kw = self.advance()
        name = self.expect("IDENT", "Expected a variable name after 'make'")
        self.expect("ASSIGN", f"Expected '=' after '{name.lexeme}'")
        expr = self.expression()
        self.end_of_line("after 'make' statement")
        return ast.Make(name.lexeme, expr, kw.line, kw.column)

    def show_stmt(self):
        kw = self.advance()
        values = [self.expression()]
        while self.check("COMMA"):
            self.advance()
            values.append(self.expression())
        self.end_of_line("after 'show' statement")
        return ast.Show(values, kw.line, kw.column)

    def when_stmt(self):
        kw = self.advance()
        branches = [self.branch(kw)]
        while self.check("ORWHEN"):
            branches.append(self.branch(self.advance()))
        else_body = []
        if self.check("OTHERWISE"):
            self.advance()
            self.end_of_line("after 'otherwise'")
            else_body = self.block(stop=("END",))
        self.expect_end("when", kw)
        return ast.When(branches, else_body, kw.line, kw.column)

    def branch(self, kw):
        cond = self.expression()
        self.expect("THEN", "Expected 'then' after the condition")
        self.end_of_line("after 'then'")
        body = self.block(stop=WHEN_STOP)
        return ast.Branch(cond, body, kw.line, kw.column)

    def repeat_stmt(self):
        kw = self.advance()
        count = self.expression()
        self.expect("TIMES", "Expected 'times' after the repeat count")
        self.end_of_line("after 'times'")
        body = self.block(stop=("END",))
        self.expect_end("repeat", kw)
        return ast.Repeat(count, body, kw.line, kw.column)

    def loop_stmt(self):
        kw = self.advance()
        var = self.expect("IDENT", "Expected a loop variable name after 'loop'")
        self.expect("FROM", f"Expected 'from' after '{var.lexeme}'")
        start = self.expression()
        self.expect("TO", "Expected 'to' after the start value")
        stop = self.expression()
        step = None
        if self.check("STEP"):
            self.advance()
            step = self.expression()
        self.end_of_line("after the loop header")
        body = self.block(stop=("END",))
        self.expect_end("loop", kw)
        return ast.Loop(var.lexeme, start, stop, body, step, kw.line, kw.column)

    def while_stmt(self):
        kw = self.advance()
        cond = self.expression()
        self.end_of_line("after the while condition")
        body = self.block(stop=("END",))
        self.expect_end("while", kw)
        return ast.While(cond, body, kw.line, kw.column)

    def define_stmt(self):
        kw = self.advance()
        name = self.expect("IDENT", "Expected a function name after 'define'")
        self.expect("LPAREN", f"Expected '(' after function name '{name.lexeme}'")
        params = []
        if not self.check("RPAREN"):
            params.append(self.expect("IDENT", "Expected a parameter name").lexeme)
            while self.check("COMMA"):
                self.advance()
                params.append(self.expect("IDENT", "Expected a parameter name").lexeme)
        self.expect("RPAREN", "Expected ')' to close the parameter list")
        self.end_of_line("after the function header")
        body = self.block(stop=("END",))
        self.expect_end("define", kw)
        return ast.Define(name.lexeme, params, body, kw.line, kw.column)

    def give_stmt(self):
        kw = self.advance()
        expr = self.expression()
        self.end_of_line("after 'give' statement")
        return ast.Give(expr, kw.line, kw.column)

    def call_stmt(self):
        name = self.advance()                       # IDENT
        if not self.check("LPAREN"):
            hint = (f" (keywords are lowercase: did you mean '{name.lexeme.lower()}'?)"
                    if name.lexeme.lower() in KEYWORDS else "")
            self.error(f"Unexpected '{name.lexeme}'; a statement can start with a name "
                       f"only when it is a function call{hint}", name)
        call = self.finish_call(name)
        self.end_of_line("after function call")
        return ast.CallStmt(call, name.line, name.column)

    def finish_call(self, name):
        self.expect("LPAREN", f"Expected '(' after '{name.lexeme}'")
        args = []
        if not self.check("RPAREN"):
            args.append(self.expression())
            while self.check("COMMA"):
                self.advance()
                args.append(self.expression())
        self.expect("RPAREN", "Expected ')' to close the argument list")
        return ast.Call(name.lexeme, args, name.line, name.column)

    # ---- expressions (one method per precedence level) ----
    def expression(self):
        return self.or_expr()

    def or_expr(self):
        left = self.and_expr()
        while self.check("OR"):
            op = self.advance()
            left = ast.Binary(left, "or", self.and_expr(), op.line, op.column)
        return left

    def and_expr(self):
        left = self.not_expr()
        while self.check("AND"):
            op = self.advance()
            left = ast.Binary(left, "and", self.not_expr(), op.line, op.column)
        return left

    def not_expr(self):
        if self.check("NOT"):
            op = self.advance()
            return ast.Unary("not", self.not_expr(), op.line, op.column)
        return self.comparison()

    def comparison(self):
        left = self.arith()
        if self.cur.type in COMPARE_OPS:
            op = self.advance()
            return ast.Binary(left, COMPARE_OPS[op.type], self.arith(), op.line, op.column)
        return left

    def arith(self):
        left = self.term()
        while self.check("PLUS", "MINUS"):
            op = self.advance()
            left = ast.Binary(left, op.lexeme, self.term(), op.line, op.column)
        return left

    def term(self):
        left = self.unary()
        while self.check("STAR", "SLASH", "PERCENT"):
            op = self.advance()
            left = ast.Binary(left, op.lexeme, self.unary(), op.line, op.column)
        return left

    def unary(self):
        if self.check("MINUS"):
            op = self.advance()
            return ast.Unary("-", self.unary(), op.line, op.column)
        return self.power()

    def power(self):
        base = self.primary()
        if self.check("POW"):
            op = self.advance()
            return ast.Binary(base, "**", self.unary(), op.line, op.column)
        return base

    def primary(self):
        tok = self.cur
        if tok.type == "NUMBER":
            self.advance()
            return ast.Number(tok.value, tok.line, tok.column)
        if tok.type == "STRING":
            self.advance()
            return ast.String(tok.value, tok.line, tok.column)
        if tok.type in ("YES", "NO"):
            self.advance()
            return ast.Boolean(tok.type == "YES", tok.line, tok.column)
        if tok.type == "IDENT":
            self.advance()
            if self.check("LPAREN"):                # IDENT "(" ... ")"  -> function call
                return self.finish_call(tok)
            return ast.Variable(tok.value, tok.line, tok.column)
        if tok.type == "LPAREN":
            self.advance()
            inner = self.expression()
            self.expect("RPAREN", "Expected ')' to close the parenthesis")
            return inner
        self.error(f"Expected an expression, found {describe(tok)}")