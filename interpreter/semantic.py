"""Semantic analysis for Nexora 2: symbol tables, scopes and type checking.

Passes (as in the Week 12 slides):
  1. Declaration pass  - collect every top-level function name/arity.
  2. Checking pass     - walk the AST, check names, scopes and types,
                         annotate every expression with its inferred type.

Types: number, string, boolean, plus
  any     = unknown at compile time (function parameters, results of
            recursive calls, or the result of an earlier error); it is
            compatible with everything and is checked again at run time.
  nothing = a function that never uses 'give'.

Scope rule: a function sees ONLY its parameters and its own variables.
Time O(n) for n AST nodes; symbol lookups are O(1) (hash tables).
"""
from . import nodes as ast
from .errors import SemanticError
from .tokens import KEYWORDS

NUM, STR, BOOL, ANY, NOTHING = "number", "string", "boolean", "any", "nothing"
ARITH = {"-", "*", "/", "%", "**"}
ORDER = {"<", "<=", ">", ">="}
EQUALITY = {"==", "!="}
LOGIC = {"and", "or"}


class FunctionInfo:
    def __init__(self, name, params):
        self.name = name
        self.params = params
        self.returns = ANY


class SemanticAnalyzer:
    def __init__(self):
        self.globals = {}               # global variable name -> type
        self.scope = self.globals       # current scope (global, or a function's locals)
        self.functions = {}             # function name -> FunctionInfo
        self.errors = []
        self.current = None             # FunctionInfo while inside a 'define'
        self.give_types = []
        self.depth = 0                  # block nesting depth (0 = top level)
        self.skip = set()               # duplicate definitions we do not re-check

    def analyze(self, program):
        self.collect_functions(program.statements)
        self.block(program.statements)
        return self.globals, self.functions, self.errors

    def error(self, message, node):
        self.errors.append(SemanticError(message, node.line, node.column))

    # ---- pass 1: declarations ----
    def collect_functions(self, stmts):
        for s in stmts:
            if not isinstance(s, ast.Define):
                continue
            if s.name in self.functions:
                self.error(f"Function '{s.name}' is already defined", s)
                self.skip.add(id(s))
                continue
            seen = set()
            for p in s.params:
                if p in seen:
                    self.error(f"Duplicate parameter '{p}' in function '{s.name}'", s)
                seen.add(p)
            self.functions[s.name] = FunctionInfo(s.name, list(s.params))

    # ---- pass 2: statements ----
    def block(self, stmts):
        for s in stmts:
            getattr(self, "check_" + type(s).__name__)(s)

    def body(self, stmts):
        self.depth += 1
        self.block(stmts)
        self.depth -= 1

    def declare(self, name, t, node):
        if name not in self.scope:
            self.scope[name] = t
        elif t != ANY and self.scope[name] not in (ANY, t):
            self.error(f"Type mismatch: '{name}' was declared as {self.scope[name]}, "
                       f"cannot assign {t}", node)

    def check_Make(self, node):
        self.declare(node.name, self.expr(node.expression), node)

    def check_Show(self, node):
        for v in node.values:
            self.expr(v)

    def condition(self, cond, kw):
        t = self.expr(cond)
        if t not in (BOOL, ANY):
            self.error(f"The condition of '{kw}' must be boolean (yes/no), found {t}", cond)

    def check_When(self, node):
        for b in node.branches:
            self.condition(b.condition, "when")
            self.body(b.body)
        self.body(node.else_body)

    def check_Repeat(self, node):
        t = self.expr(node.count)
        if t not in (NUM, ANY):
            self.error(f"'repeat' needs a number of times, found {t}", node.count)
        self.body(node.body)

    def check_Loop(self, node):
        for part, label in ((node.start, "start"), (node.stop, "stop"), (node.step, "step")):
            if part is not None:
                t = self.expr(part)
                if t not in (NUM, ANY):
                    self.error(f"The loop {label} value must be a number, found {t}", part)
        self.declare(node.var, NUM, node)
        self.body(node.body)

    def check_While(self, node):
        self.condition(node.condition, "while")
        self.body(node.body)

    def check_Define(self, node):
        if id(node) in self.skip:
            return
        if self.depth > 0 or self.current is not None:
            self.error("Functions can only be defined at the top level of the program", node)
            return
        info = self.functions[node.name]
        saved = (self.scope, self.current, self.give_types)
        self.scope = {p: ANY for p in node.params}
        self.current, self.give_types = info, []
        self.body(node.body)
        info.returns = self.infer_return(self.give_types)
        self.scope, self.current, self.give_types = saved

    @staticmethod
    def infer_return(types):
        if not types:
            return NOTHING
        distinct = set(types)
        return distinct.pop() if len(distinct) == 1 else ANY

    def check_Give(self, node):
        t = self.expr(node.expression)
        if self.current is None:
            self.error("'give' can only be used inside a function", node)
        else:
            self.give_types.append(t)

    def check_CallStmt(self, node):
        node.call.inferred = self.type_Call(node.call)      # result may be ignored

    # ---- expressions ----
    def expr(self, node):
        t = getattr(self, "type_" + type(node).__name__)(node)
        if t == NOTHING:
            self.error(f"Function '{node.name}' never gives a value, so it cannot be used "
                       f"inside an expression", node)
            t = ANY
        node.inferred = t
        return t

    def type_Number(self, n):
        return NUM

    def type_String(self, n):
        return STR

    def type_Boolean(self, n):
        return BOOL

    def type_Variable(self, n):
        if n.name in self.scope:
            return self.scope[n.name]
        if self.current is not None and n.name in self.globals:
            hint = " (functions cannot see global variables; pass it as a parameter)"
        elif n.name.lower() in KEYWORDS and n.name != n.name.lower():
            hint = f" (keywords are lowercase: did you mean '{n.name.lower()}'?)"
        else:
            hint = " (use 'make' before using it)"
        self.error(f"Undeclared variable '{n.name}'{hint}", n)
        self.scope[n.name] = ANY                    # report each name only once
        return ANY

    def type_Call(self, n):
        for a in n.args:
            self.expr(a)
        info = self.functions.get(n.name)
        if info is None:
            self.error(f"Unknown function '{n.name}' (use 'define' first)", n)
            return ANY
        if len(n.args) != len(info.params):
            self.error(f"Function '{n.name}' expects {len(info.params)} argument(s), "
                       f"got {len(n.args)}", n)
        return info.returns

    def type_Unary(self, n):
        t = self.expr(n.operand)
        want = NUM if n.op == "-" else BOOL
        if t not in (want, ANY):
            self.error(f"Operator '{n.op}' expects {want}, found {t}", n)
        return want

    def type_Binary(self, n):
        lt, rt = self.expr(n.left), self.expr(n.right)
        op = n.op
        if op == "+":
            if lt == rt == NUM:
                return NUM
            if STR in (lt, rt):
                return STR                            # string + anything = text
            if ANY in (lt, rt):
                return ANY
            self.error(f"Operator '+' cannot be applied to {lt} and {rt}", n)
            return NUM
        if op in ARITH:
            self.need(n, lt, rt, NUM, "two numbers")
            return NUM
        if op in ORDER:
            ok = ANY in (lt, rt) or (lt == rt and lt in (NUM, STR))
            if not ok:
                self.error(f"Operator '{op}' expects two numbers or two strings, "
                           f"found {lt} and {rt}", n)
            return BOOL
        if op in EQUALITY:
            if lt != rt and ANY not in (lt, rt):
                self.error(f"Operator '{op}' compares values of the same type, "
                           f"found {lt} and {rt}", n)
            return BOOL
        if op in LOGIC:
            self.need(n, lt, rt, BOOL, "two booleans (yes/no)")
            return BOOL
        return ANY

    def need(self, n, lt, rt, want, text):
        if lt not in (want, ANY) or rt not in (want, ANY):
            self.error(f"Operator '{n.op}' expects {text}, found {lt} and {rt}", n)