from dataclasses import dataclass, field
from typing import Any, List, Optional


# ---- expressions (carry an `inferred` type filled in by the semantic analyser) ----
@dataclass
class Number:
    value: Any
    line: int = 0
    column: int = 0
    inferred: Optional[str] = None


@dataclass
class String:
    value: str
    line: int = 0
    column: int = 0
    inferred: Optional[str] = None


@dataclass
class Boolean:
    value: bool
    line: int = 0
    column: int = 0
    inferred: Optional[str] = None


@dataclass
class Variable:
    name: str
    line: int = 0
    column: int = 0
    inferred: Optional[str] = None


@dataclass
class Unary:
    op: str
    operand: Any
    line: int = 0
    column: int = 0
    inferred: Optional[str] = None


@dataclass
class Binary:
    left: Any
    op: str
    right: Any
    line: int = 0
    column: int = 0
    inferred: Optional[str] = None


@dataclass
class Call:
    name: str
    args: List[Any]
    line: int = 0
    column: int = 0
    inferred: Optional[str] = None


# ---- statements ----
@dataclass
class Make:
    name: str
    expression: Any
    line: int = 0
    column: int = 0


@dataclass
class Show:
    values: List[Any]
    line: int = 0
    column: int = 0


@dataclass
class Branch:
    condition: Any
    body: List[Any]
    line: int = 0
    column: int = 0


@dataclass
class When:
    branches: List[Branch]
    else_body: List[Any] = field(default_factory=list)
    line: int = 0
    column: int = 0


@dataclass
class Repeat:
    count: Any
    body: List[Any]
    line: int = 0
    column: int = 0


@dataclass
class Loop:
    var: str
    start: Any
    stop: Any
    body: List[Any]
    step: Optional[Any] = None
    line: int = 0
    column: int = 0


@dataclass
class While:
    condition: Any
    body: List[Any]
    line: int = 0
    column: int = 0


@dataclass
class Define:
    name: str
    params: List[str]
    body: List[Any]
    line: int = 0
    column: int = 0


@dataclass
class Give:
    expression: Any
    line: int = 0
    column: int = 0


@dataclass
class CallStmt:
    call: Call
    line: int = 0
    column: int = 0


@dataclass
class Program:
    statements: List[Any]
    line: int = 1
    column: int = 1