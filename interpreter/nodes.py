"""nodes.py - the AST (Abstract Syntax Tree) node classes.

What this file does:
    Defines one small class for every kind of thing that can appear in a
    Nexora program. The Parser builds a tree out of these objects; the
    Semantic Analyser and the Interpreter then walk over that tree.

    Example: the line  `make x = 1 + 2`  becomes
        Make(name="x", expression=Binary(Number(1), "+", Number(2)))

There are two groups:
    * Expressions - produce a value (numbers, strings, variables, operators, calls).
      They have an `inferred` field that the semantic analyser fills with the
      expression's type ("number", "string", ...). That makes it an *annotated* AST.
    * Statements  - do something (make, show, when, loops, define, ...).

Every node stores its `line` and `column` so errors can point at the right place.
These classes contain data only; there is no logic in this file.
"""
from dataclasses import dataclass, field
from typing import Any, List, Optional


# ---- expressions (carry an `inferred` type filled in by the semantic analyser) ----
@dataclass
class Number:
    """A number written in the code, e.g. 42 or 3.14."""
    value: Any
    line: int = 0
    column: int = 0
    inferred: Optional[str] = None


@dataclass
class String:
    """A text value written in the code, e.g. "hello"."""
    value: str
    line: int = 0
    column: int = 0
    inferred: Optional[str] = None


@dataclass
class Boolean:
    """A yes/no value: the keywords `yes` (True) and `no` (False)."""
    value: bool
    line: int = 0
    column: int = 0
    inferred: Optional[str] = None


@dataclass
class Variable:
    """The use of a variable's value, e.g. `score` in `show score`."""
    name: str
    line: int = 0
    column: int = 0
    inferred: Optional[str] = None


@dataclass
class Unary:
    """An operator with ONE operand: `-x` (negate) or `not x`."""
    op: str
    operand: Any
    line: int = 0
    column: int = 0
    inferred: Optional[str] = None


@dataclass
class Binary:
    """An operator with TWO operands: `a + b`, `a and b`, `a < b`, `a ** b`, ..."""
    left: Any
    op: str
    right: Any
    line: int = 0
    column: int = 0
    inferred: Optional[str] = None


@dataclass
class Call:
    """A function call used as a value, e.g. `square(3)`. `args` is the list of arguments."""
    name: str
    args: List[Any]
    line: int = 0
    column: int = 0
    inferred: Optional[str] = None


# ---- statements ----
@dataclass
class Make:
    """`make x = expr` - create a variable or give it a new value."""
    name: str
    expression: Any
    line: int = 0
    column: int = 0


@dataclass
class Show:
    """`show a, b, c` - print one or more values on one line. `values` is the list of expressions."""
    values: List[Any]
    line: int = 0
    column: int = 0


@dataclass
class Branch:
    """One `when ... then` / `orwhen ... then` part: a condition and the statements to run if true."""
    condition: Any
    body: List[Any]
    line: int = 0
    column: int = 0


@dataclass
class When:
    """A whole `when / orwhen / otherwise / end` chain: a list of Branch objects plus the `otherwise` body."""
    branches: List[Branch]
    else_body: List[Any] = field(default_factory=list)
    line: int = 0
    column: int = 0


@dataclass
class Repeat:
    """`repeat N times ... end` - run the body a fixed number of times."""
    count: Any
    body: List[Any]
    line: int = 0
    column: int = 0


@dataclass
class Loop:
    """`loop i from a to b [step s] ... end` - count a variable from `start` to `stop` (inclusive)."""
    var: str
    start: Any
    stop: Any
    body: List[Any]
    step: Optional[Any] = None
    line: int = 0
    column: int = 0


@dataclass
class While:
    """`while condition ... end` - repeat the body as long as the condition is true."""
    condition: Any
    body: List[Any]
    line: int = 0
    column: int = 0


@dataclass
class Define:
    """`define name(params) ... end` - create a function. `params` is a list of parameter names."""
    name: str
    params: List[str]
    body: List[Any]
    line: int = 0
    column: int = 0


@dataclass
class Give:
    """`give expr` - end the current function and hand back a result."""
    expression: Any
    line: int = 0
    column: int = 0


@dataclass
class CallStmt:
    """A function call used as a whole statement, e.g. `hello()` - the result is ignored."""
    call: Call
    line: int = 0
    column: int = 0


@dataclass
class Program:
    """The root of the tree: the whole program is just a list of statements."""
    statements: List[Any]
    line: int = 1
    column: int = 1