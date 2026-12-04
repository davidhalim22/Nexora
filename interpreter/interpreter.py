"""Tree-walking interpreter for Nexora 2.

Every function call gets its own environment (dictionary), so functions only
see their parameters and local variables. 'give' is implemented with a
ReturnSignal exception caught by the call. Step and call-depth counters stop
runaway loops and infinite recursion. Run-time type checks cover the places
where the compiler only knew the type 'any'.
"""
import operator
from dataclasses import fields, is_dataclass

from . import nodes as ast
from .errors import NexoraRuntimeError

DEFAULT_MAX_STEPS = 500_000
MAX_CALL_DEPTH = 100
MAX_EXPONENT = 1000
COMPARE = {"<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge}


def typename(v):
    if isinstance(v, bool):
        return "boolean"
    if isinstance(v, (int, float)):
        return "number"
    if isinstance(v, str):
        return "string"
    return "nothing"


def format_value(v):
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, float):
        return str(int(v)) if v.is_integer() else f"{v:.10g}"
    return str(v)


class ReturnSignal(Exception):
    def __init__(self, value):
        self.value = value


class Interpreter:
    def __init__(self, max_steps=DEFAULT_MAX_STEPS, max_depth=MAX_CALL_DEPTH):
        self.globals = {}
        self.env = self.globals
        self.functions = {}
        self.output = []
        self.steps = 0
        self.depth = 0
        self.max_steps = max_steps
        self.max_depth = max_depth

    def run(self, program):
        for s in program.statements:                  # functions may be called before their definition
            if isinstance(s, ast.Define):
                self.functions[s.name] = s
        try:
            self.exec_block(program.statements)
        except ReturnSignal:
            pass
        return self.output

    # ---- helpers ----
    def err(self, message, node):
        return NexoraRuntimeError(message, node.line, node.column)

    def tick(self, node):
        self.steps += 1
        if self.steps > self.max_steps:
            raise self.err(f"Execution limit of {self.max_steps} steps exceeded "
                           f"(infinite loop?)", node)

    def truth(self, expr, what):
        v = self.eval(expr)
        if not isinstance(v, bool):
            raise self.err(f"The condition of '{what}' must be yes or no, found {typename(v)}", expr)
        return v

    def number(self, expr, what):
        v = self.eval(expr)
        if typename(v) != "number":
            raise self.err(f"{what} must be a number, found {typename(v)}", expr)
        return v

    # ---- statements ----
    def exec_block(self, stmts):
        for s in stmts:
            self.tick(s)
            getattr(self, "exec_" + type(s).__name__)(s)

    def exec_Make(self, n):
        self.env[n.name] = self.eval(n.expression)

    def exec_Show(self, n):
        self.output.append(" ".join(format_value(self.eval(v)) for v in n.values))

    def exec_When(self, n):
        for b in n.branches:
            if self.truth(b.condition, "when"):
                self.exec_block(b.body)
                return
        self.exec_block(n.else_body)

    def exec_Repeat(self, n):
        count = self.number(n.count, "The repeat count")
        if isinstance(count, float) and not count.is_integer():
            raise self.err("The repeat count must be a whole number", n.count)
        for _ in range(int(count)):
            self.tick(n)
            self.exec_block(n.body)

    def exec_Loop(self, n):
        cur = self.number(n.start, "The loop start")
        stop = self.number(n.stop, "The loop stop")
        step = self.number(n.step, "The loop step") if n.step is not None else 1
        if step == 0:
            raise self.err("The loop step cannot be 0", n.step or n)
        while (cur <= stop) if step > 0 else (cur >= stop):
            self.tick(n)
            self.env[n.var] = cur
            self.exec_block(n.body)
            cur += step

    def exec_While(self, n):
        while self.truth(n.condition, "while"):
            self.tick(n)
            self.exec_block(n.body)

    def exec_Define(self, n):
        pass                                          # registered before the run starts

    def exec_Give(self, n):
        raise ReturnSignal(self.eval(n.expression))

    def exec_CallStmt(self, n):
        self.call(n.call)                             # result is ignored

    # ---- function calls ----
    def call(self, n):
        fn = self.functions.get(n.name)
        if fn is None:
            raise self.err(f"Unknown function '{n.name}'", n)
        args = [self.eval(a) for a in n.args]
        if len(args) != len(fn.params):
            raise self.err(f"Function '{n.name}' expects {len(fn.params)} argument(s), "
                           f"got {len(args)}", n)
        if self.depth >= self.max_depth:
            raise self.err(f"Call depth limit of {self.max_depth} exceeded "
                           f"(infinite recursion?)", n)
        self.tick(n)
        saved, self.env = self.env, dict(zip(fn.params, args))
        self.depth += 1
        try:
            self.exec_block(fn.body)
            return None
        except ReturnSignal as r:
            return r.value
        finally:
            self.env = saved
            self.depth -= 1

    # ---- expressions ----
    def eval(self, n):
        return getattr(self, "eval_" + type(n).__name__)(n)

    def eval_Number(self, n):
        return n.value

    def eval_String(self, n):
        return n.value

    def eval_Boolean(self, n):
        return n.value

    def eval_Variable(self, n):
        if n.name not in self.env:
            raise self.err(f"Variable '{n.name}' has no value yet", n)
        return self.env[n.name]

    def eval_Call(self, n):
        value = self.call(n)
        if value is None:
            raise self.err(f"Function '{n.name}' did not give a value", n)
        return value

    def eval_Unary(self, n):
        v = self.eval(n.operand)
        if n.op == "-":
            if typename(v) != "number":
                raise self.err(f"Operator '-' needs a number, found {typename(v)}", n)
            return -v
        if not isinstance(v, bool):
            raise self.err(f"Operator 'not' needs yes/no, found {typename(v)}", n)
        return not v

    def eval_Binary(self, n):
        op = n.op
        if op in ("and", "or"):                       # short-circuit
            left = self.eval(n.left)
            if not isinstance(left, bool):
                raise self.err(f"Operator '{op}' needs yes/no, found {typename(left)}", n.left)
            if (op == "and") != left:                 # and+no -> no ; or+yes -> yes
                return left
            right = self.eval(n.right)
            if not isinstance(right, bool):
                raise self.err(f"Operator '{op}' needs yes/no, found {typename(right)}", n.right)
            return right
        l, r = self.eval(n.left), self.eval(n.right)
        if op == "+":
            if isinstance(l, str) or isinstance(r, str):
                return format_value(l) + format_value(r)
            return self.arithmetic(op, l, r, n)
        if op in ("==", "!="):
            same = typename(l) == typename(r) and l == r
            return same if op == "==" else not same
        if op in COMPARE:
            if typename(l) != typename(r) or typename(l) not in ("number", "string"):
                raise self.err(f"Operator '{op}' needs two numbers or two strings, "
                               f"found {typename(l)} and {typename(r)}", n)
            return COMPARE[op](l, r)
        return self.arithmetic(op, l, r, n)

    def arithmetic(self, op, l, r, n):
        if typename(l) != "number" or typename(r) != "number":
            raise self.err(f"Operator '{op}' needs two numbers, found "
                           f"{typename(l)} and {typename(r)}", n)
        if op == "+":
            return l + r
        if op == "-":
            return l - r
        if op == "*":
            return l * r
        if op in ("/", "%"):
            if r == 0:
                raise self.err("Division by zero" if op == "/" else "Modulo by zero", n)
            if op == "%":
                return l % r
            if isinstance(l, int) and isinstance(r, int) and l % r == 0:
                return l // r
            return l / r
        # op == "**"
        if abs(r) > MAX_EXPONENT:
            raise self.err(f"Exponent too large (limit is {MAX_EXPONENT})", n)
        if l == 0 and r < 0:
            raise self.err("Division by zero (0 raised to a negative power)", n)
        if l < 0 and isinstance(r, float) and not r.is_integer():
            raise self.err("A negative number cannot be raised to a fractional power", n)
        return l ** r


def ast_to_dict(node):
    """Convert the AST to plain dicts/lists (for JSON / display)."""
    if isinstance(node, list):
        return [ast_to_dict(x) for x in node]
    if is_dataclass(node):
        d = {"node": type(node).__name__}
        for f in fields(node):
            v = getattr(node, f.name)
            if f.name in ("line", "column"):
                continue
            if f.name == "inferred":
                if v is not None:
                    d["type"] = v
                continue
            d[f.name] = ast_to_dict(v)
        return d
    return node