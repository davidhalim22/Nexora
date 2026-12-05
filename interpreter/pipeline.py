"""Full pipeline: lex -> parse -> semantic check -> run."""
import sys
import time

from .errors import NexoraError, NexoraRuntimeError
from .lexer import Lexer
from .parser import Parser
from .semantic import SemanticAnalyzer
from .interpreter import Interpreter, ast_to_dict, DEFAULT_MAX_STEPS

STAGES = ("lexer", "parser", "semantic", "runtime")


def run(source, max_steps=DEFAULT_MAX_STEPS):
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 8000))    # room for deep Nexora calls
    result = {
        "success": False,
        "output": [],
        "tokens": [],
        "ast": None,
        "symbols": {},
        "functions": {},
        "errors": [],
        "stages": {s: "pending" for s in STAGES},
        "timings_ms": {},
        "steps": 0,
    }

    def timed(stage, fn):
        t0 = time.perf_counter()
        try:
            return fn()
        finally:
            result["timings_ms"][stage] = round((time.perf_counter() - t0) * 1000, 3)

    def fail(stage, errors):
        result["stages"][stage] = "failed"
        result["errors"] = [e.to_dict() for e in errors]
        for s in STAGES:
            if result["stages"][s] == "pending":
                result["stages"][s] = "skipped"
        return result

    try:
        tokens = timed("lexer", lambda: Lexer(source).tokenize())
        result["tokens"] = [t.to_dict() for t in tokens]
        result["stages"]["lexer"] = "ok"
    except NexoraError as e:
        return fail("lexer", [e])

    try:
        program = timed("parser", lambda: Parser(tokens).parse())
        result["stages"]["parser"] = "ok"
    except NexoraError as e:
        return fail("parser", [e])

    variables, functions, errors = timed("semantic", lambda: SemanticAnalyzer().analyze(program))
    result["ast"] = ast_to_dict(program)
    result["symbols"] = dict(variables)
    result["functions"] = {name: {"params": f.params, "returns": f.returns}
                           for name, f in functions.items()}
    if errors:
        return fail("semantic", errors)
    result["stages"]["semantic"] = "ok"

    interp = Interpreter(max_steps)
    try:
        timed("runtime", lambda: interp.run(program))
        result["stages"]["runtime"] = "ok"
        result["success"] = True
    except NexoraRuntimeError as e:
        result["errors"] = [e.to_dict()]
        result["stages"]["runtime"] = "failed"
    except RecursionError:
        result["errors"] = [{"stage": "runtime", "line": 0, "column": 0,
                             "message": "Expression nested too deeply"}]
        result["stages"]["runtime"] = "failed"
    result["output"] = interp.output
    result["steps"] = interp.steps
    return result