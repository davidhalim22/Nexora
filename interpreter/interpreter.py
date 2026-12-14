"""interpreter.py - STAGE 4: execution (the tree-walking interpreter).

What this file does:
    Runs the program. It walks over the AST and performs each node: it stores
    variables, does arithmetic, prints output, follows `when` branches, repeats
    loops and calls functions. It does not translate to machine code; it
    executes the tree directly.

Key ideas:
    * Every function call gets its own environment (a dictionary), so a
      function only sees its parameters and its own variables.
    * `give` is implemented with a ReturnSignal exception that is caught by
      the function call.
    * A step counter and a call-depth counter stop infinite loops and
      infinite recursion instead of freezing the program.
    * Run-time type checks cover the places where the compiler only knew the
      type 'any'.

Input : the (already type-checked) Program node.
Output: the list of lines that `show` printed.
Time O(steps executed), space O(variables + call depth).
"""
import operator
from dataclasses import fields, is_dataclass

from . import nodes as ast
from .errors import NexoraRuntimeError

DEFAULT_MAX_STEPS = 500_000     # stop after this many statements (infinite-loop guard)
MAX_CALL_DEPTH = 100            # stop after this many nested calls (infinite-recursion guard)
MAX_EXPONENT = 1000             # refuse exponents bigger than this, e.g. 9 ** 9 ** 9
COMPARE = {"<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge}


def typename(v):
    """Return the Nexora type name of a Python value: "boolean", "number", "string" or "nothing".

    The boolean check must come first because in Python True/False are also numbers.
    """
    if isinstance(v, bool):
        return "boolean"
    if isinstance(v, (int, float)):
        return "number"
    if isinstance(v, str):
        return "string"
    return "nothing"


def format_value(v):
    """Turn a value into the text that `show` prints: yes/no for booleans, 5 instead of 5.0 for whole floats."""
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, float):
        return str(int(v)) if v.is_integer() else f"{v:.10g}"
    return str(v)


class ReturnSignal(Exception):
    """Used by `give` to jump out of a function. Carries the returned value; not a real error."""

    def __init__(self, value):
        """Store the value that the function is giving back."""
        self.value = value


class Interpreter:
    """Executes a Program by walking its AST."""

    def __init__(self, max_steps=DEFAULT_MAX_STEPS, max_depth=MAX_CALL_DEPTH):
        """Create empty state: variables, function table, output list and the safety counters."""
        self.globals = {}               # global variables
        self.env = self.globals         # the CURRENT environment (changes inside function calls)
        self.functions = {}             # function name -> Define node
        self.output = []                # lines printed by `show`
        self.steps = 0                  # statements executed so far
        self.depth = 0                  # current function-call nesting
        self.max_steps = max_steps
        self.max_depth = max_depth

    def run(self, program):
        """Run the whole program and return the list of printed lines.

        First registers every top-level function so it can be called before it is defined.
        """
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
        """Build a NexoraRuntimeError positioned at `node` (the caller does the `raise`)."""
        return NexoraRuntimeError(message, node.line, node.column)

    def tick(self, node):
        """Count one executed step; raise an error if the step limit is exceeded (infinite loop guard)."""
        self.steps += 1
        if self.steps > self.max_steps:
            raise self.err(f"Execution limit of {self.max_steps} steps exceeded "
                           f"(infinite loop?)", node)

    def truth(self, expr, what):
        """Evaluate a condition and make sure it is yes/no. `what` names the keyword for the error message."""
        v = self.eval(expr)
        if not isinstance(v, bool):
            raise self.err(f"The condition of '{what}' must be yes or no, found {typename(v)}", expr)
        return v

    def number(self, expr, what):
        """Evaluate an expression and make sure the result is a number. `what` describes it for the error."""
        v = self.eval(expr)
        if typename(v) != "number":
            raise self.err(f"{what} must be a number, found {typename(v)}", expr)
        return v

    # ---- statements ----
    def exec_block(self, stmts):
        """Execute a list of statements in order, counting each as one step.

        Dispatches to the matching exec_<NodeName> method.
        """
        for s in stmts:
            self.tick(s)
            getattr(self, "exec_" + type(s).__name__)(s)

    def exec_Make(self, n):
        """`make x = expr`: evaluate the expression and store it in the current environment."""
        self.env[n.name] = self.eval(n.expression)

    def exec_Show(self, n):
        """`show a, b`: evaluate each value, format it, join them with spaces and add the line to the output."""
        self.output.append(" ".join(format_value(self.eval(v)) for v in n.values))

    def exec_When(self, n):
        """`when` chain: run the body of the FIRST branch whose condition is true, else the `otherwise` body."""
        for b in n.branches:
            if self.truth(b.condition, "when"):
                self.exec_block(b.body)
                return
        self.exec_block(n.else_body)

    def exec_Repeat(self, n):
        """`repeat N times`: run the body N times (N must be a whole number)."""
        count = self.number(n.count, "The repeat count")
        if isinstance(count, float) and not count.is_integer():
            raise self.err("The repeat count must be a whole number", n.count)
        for _ in range(int(count)):
            self.tick(n)
            self.exec_block(n.body)

    def exec_Loop(self, n):
        """`loop i from a to b step s`: count from a to b (inclusive) in steps of s, setting `i` each time.

        The step defaults to 1, may be negative (counting down), and cannot be 0.
        """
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
        """`while cond`: keep running the body while the condition is true."""
        while self.truth(n.condition, "while"):
            self.tick(n)
            self.exec_block(n.body)

    def exec_Define(self, n):
        """`define ...`: nothing to do when reached; functions were already registered in run()."""
        pass                                          # registered before the run starts

    def exec_Give(self, n):
        """`give expr`: evaluate the value and jump out of the current function by raising ReturnSignal."""
        raise ReturnSignal(self.eval(n.expression))

    def exec_CallStmt(self, n):
        """A call used as a statement: run the function and throw its result away."""
        self.call(n.call)                             # result is ignored

    # ---- function calls ----
    def call(self, n):
        """Run a function call and return its result (None if the function never gave a value).

        Steps: find the function, evaluate the arguments in the CALLER's environment, check the
        argument count and recursion depth, switch to a fresh environment that holds only the
        parameters, run the body, and always restore the caller's environment afterwards.
        """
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
        """Evaluate any expression node and return its value. Dispatches to eval_<NodeName>."""
        return getattr(self, "eval_" + type(n).__name__)(n)

    def eval_Number(self, n):
        """A number literal evaluates to its value."""
        return n.value

    def eval_String(self, n):
        """A text literal evaluates to its text."""
        return n.value

    def eval_Boolean(self, n):
        """`yes` / `no` evaluate to True / False."""
        return n.value

    def eval_Variable(self, n):
        """Read a variable from the current environment (error if it has no value yet)."""
        if n.name not in self.env:
            raise self.err(f"Variable '{n.name}' has no value yet", n)
        return self.env[n.name]

    def eval_Call(self, n):
        """A function call used inside an expression: it must give back a value."""
        value = self.call(n)
        if value is None:
            raise self.err(f"Function '{n.name}' did not give a value", n)
        return value

    def eval_Unary(self, n):
        """Evaluate `-x` (needs a number) or `not x` (needs yes/no)."""
        v = self.eval(n.operand)
        if n.op == "-":
            if typename(v) != "number":
                raise self.err(f"Operator '-' needs a number, found {typename(v)}", n)
            return -v
        if not isinstance(v, bool):
            raise self.err(f"Operator 'not' needs yes/no, found {typename(v)}", n)
        return not v

    def eval_Binary(self, n):
        """Evaluate a two-operand expression.

        `and`/`or` are short-circuit (the right side is skipped when the left decides the result).
        `+` joins text if either side is text, `==`/`!=` never fail on different types, and the
        ordering comparisons need two numbers or two strings. The rest go to arithmetic().
        """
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
        """Do + - * / % ** on two numbers, with the run-time safety checks.

        Rejects non-numbers, division/modulo by zero, huge exponents, 0 to a negative power,
        and a negative base with a fractional exponent. `/` gives a whole number when exact.
        """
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
    """Convert the AST to plain dicts/lists (for JSON / display).

    Each node becomes {"node": ClassName, field: value, ...}; line/column are left out and the
    inferred type is shown as "type". Works recursively on nested nodes and lists.
    """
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