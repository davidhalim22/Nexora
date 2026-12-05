# Nexora 2 design notes (material for the report)

## Pipeline
source text -> Lexer -> tokens -> Parser -> AST -> Semantic analyser -> annotated AST + symbol tables -> Interpreter -> output

## Tokens
| Token | Pattern |
|---|---|
| IDENT | `[a-zA-Z_][a-zA-Z0-9_]*` (unless a keyword) |
| NUMBER | `[0-9]+(\.[0-9]+)?` |
| STRING | `"..."` with escapes `\n \t \" \\` |
| Keywords (lowercase only) | make show when then orwhen otherwise repeat times loop from to step while define give end and or not yes no |
| Operators | `+ - * / % ** = == != < <= > >= ( ) ,` |
| Skipped | spaces, tabs, `// comments` |

## Grammar (EBNF, LL(1))
See the docstring at the top of `interpreter/parser.py`.

## Complexity (n = input size)
| Stage | Algorithm | Time | Space |
|---|---|---|---|
| Lexer | single-pass scanner, 2-char lookahead | O(n) | O(n) |
| Parser | predictive recursive descent | O(t), t tokens | O(t) + O(d) stack |
| Semantic | declaration pass + one AST walk, hash-table scopes | O(m), m nodes | O(v + f) |
| Interpreter | tree walking, one dict per call frame | O(steps) | O(v + depth) |

## Semantic rules
1. Variables need `make` before use; a variable keeps the type of its first `make`.
2. A function sees only its parameters and its own variables (no globals).
3. Functions are declared in a first pass, so they can be called before they are defined and can call each other.
4. `give` is only allowed inside a function; `define` only at the top level.
5. Calls must match the function's argument count.
6. `when`/`orwhen`/`while` conditions must be boolean; `repeat` and `loop` need numbers.
7. Type `any` (parameters, errors) is accepted at compile time and checked again at run time.