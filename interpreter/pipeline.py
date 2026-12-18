"""pipeline.py - runs all four compiler stages in order.

What this file does:
    Provides run(source), the single function the rest of the project calls
    (the web server, the command-line tool, the tests and the benchmark).
    It runs:  Lexer -> Parser -> Semantic analyser -> Interpreter,
    stops at the first stage that fails, times each stage, and returns ONE
    dictionary with everything the user may want to see: the output, the
    tokens, the AST, the symbol tables, the errors, and the status of each stage.
"""
import sys
import time

from .errors import NexoraError, NexoraRuntimeError, ParserError, SemanticError
from .lexer import Lexer
from .parser import Parser
from .semantic import SemanticAnalyzer
from .interpreter import Interpreter, ast_to_dict, DEFAULT_MAX_STEPS

STAGES = ("lexer", "parser", "semantic", "runtime")


def run(source, max_steps=DEFAULT_MAX_STEPS):
    """Compile and run a Nexora program given as text; return a result dictionary.

    Result keys: success, output, tokens, ast, symbols, functions, errors,
    stages (ok / failed / skipped / pending per stage), timings_ms, steps.
    `max_steps` is the infinite-loop limit passed on to the interpreter.
    """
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
        """Run fn(), record how many milliseconds it took under `stage`, and return its result."""
        t0 = time.perf_counter()
        try:
            return fn()
        finally:
            result["timings_ms"][stage] = round((time.perf_counter() - t0) * 1000, 3)

    def fail(stage, errors):
        """Mark `stage` as failed, store its errors, mark later stages as skipped, and return the result."""
        result["stages"][stage] = "failed"
        result["errors"] = [e.to_dict() for e in errors]
        for s in STAGES:
            if result["stages"][s] == "pending":
                result["stages"][s] = "skipped"
        return result

    # Stage 1: lexer - characters -> tokens
    try:
        tokens = timed("lexer", lambda: Lexer(source).tokenize())
        result["tokens"] = [t.to_dict() for t in tokens]
        result["stages"]["lexer"] = "ok"
    except NexoraError as e:
        return fail("lexer", [e])

    # Stage 2: parser - tokens -> AST
    try:
        program = timed("parser", lambda: Parser(tokens).parse())
        result["stages"]["parser"] = "ok"
    except NexoraError as e:
        return fail("parser", [e])
    except RecursionError:      # very deeply nested brackets exceed Python's recursion limit
        return fail("parser", [ParserError("Program is nested too deeply")])

    # Stage 3: semantic analysis - check names, scopes and types (may report several errors)
    try:
        variables, functions, errors = timed("semantic", lambda: SemanticAnalyzer().analyze(program))
        result["ast"] = ast_to_dict(program)
    except RecursionError:      # very long or deep expressions make the tree walk too deep
        return fail("semantic", [SemanticError("Expression is nested too deeply")])
    result["symbols"] = dict(variables)
    result["functions"] = {name: {"params": f.params, "returns": f.returns}
                           for name, f in functions.items()}
    if errors:
        return fail("semantic", errors)
    result["stages"]["semantic"] = "ok"

    # Stage 4: interpreter - run the program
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