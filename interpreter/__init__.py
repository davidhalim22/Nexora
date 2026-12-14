"""interpreter package - the Nexora language engine.

What this file does:
    Makes the `interpreter` folder a Python package and re-exports the main
    names, so other files can simply write `from interpreter import run`.

The package contains one module per compiler stage:
    tokens.py / errors.py  - shared definitions
    lexer.py               - stage 1: text -> tokens
    nodes.py               - AST node classes
    parser.py              - stage 2: tokens -> AST
    semantic.py            - stage 3: scope and type checks
    interpreter.py         - stage 4: run the AST
    pipeline.py            - runs all stages with run(source)
"""
from .pipeline import run
from .lexer import Lexer
from .parser import Parser
from .semantic import SemanticAnalyzer
from .interpreter import Interpreter

__all__ = ["run", "Lexer", "Parser", "SemanticAnalyzer", "Interpreter"]