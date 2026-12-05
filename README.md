# Nexora 2

**Nexora** is a small programming language with an interpreter written in Python. It was built for the
*Compilation Techniques* final project to show every stage of a language front end working together:

```
source text → Lexer → tokens → Parser → AST → Semantic analyser → typed AST → Interpreter → output
```

Everything that matters is written by hand: the scanner, the recursive-descent parser, the symbol tables and
type checker, and the tree-walking interpreter. A Flask web page lets you write a program, run it, and inspect
every intermediate result (tokens, syntax tree, symbol table).

## Highlights

- Readable, lowercase keywords: `make`, `show`, `when`, `orwhen`, `otherwise`, `repeat`, `loop`, `while`, `define`, `give`
- Numbers, strings and booleans (`yes` / `no`), with `+ - * / % **` and comparison / logic operators
- Conditions with chains (`when … orwhen … otherwise`), counted loops (`repeat`, `loop … from … to … step`) and `while`
- Functions with parameters, return values, recursion, and calls before their definition
- A real semantic stage: scopes, argument-count checks, type checking and return-type inference
- All semantic errors are reported together, each with line and column
- Safety limits for infinite loops, infinite recursion and huge exponents

## Quick start

Requires Python 3.10 or newer.

```bash
python -m venv venv
# Windows PowerShell:   .\venv\Scripts\Activate.ps1
# macOS / Linux:        source venv/bin/activate
pip install -r requirements.txt

python app.py          # then open http://127.0.0.1:5000
```

Other ways to run it:

```bash
python cli.py examples/showcase.nex                 # run a program
python cli.py examples/showcase.nex --tokens        # also print the token stream
python cli.py examples/showcase.nex --ast           # also print the typed AST as JSON
python -m unittest discover -v                      # run the 86 tests
python benchmark.py                                 # time each stage on growing programs
```

## A first program

```
// Squares and a chain of conditions
define square(n)
    give n ** 2
end

make total = 0
loop i from 1 to 5
    make total = total + square(i)
end
show "Sum of squares:", total

make score = 72
when score >= 90 then
    show "Grade A"
orwhen score >= 70 then
    show "Grade B"
otherwise
    show "Grade C"
end
```

Output:

```
Sum of squares: 55
Grade B
```

## Language guide

### Basics

| Feature | Syntax | Notes |
|---|---|---|
| Comment | `// text` | to the end of the line |
| Variable | `make x = 5` | the type is fixed by the first `make` |
| Output | `show a, b, c` | values are joined with single spaces |
| Types | `number`, `string`, `boolean` | booleans are written `yes` and `no` |
| Text | `"hello\n"` | escapes: `\n  \t  \"  \\` |

One statement per line. Keywords are lowercase only (`SHOW` is an ordinary name, not a keyword).

### Operators (lowest to highest precedence)

| Level | Operators | Notes |
|---|---|---|
| 1 | `or` | short-circuit |
| 2 | `and` | short-circuit |
| 3 | `not` | |
| 4 | `==  !=  <  <=  >  >=` | one comparison per expression; `==` needs the same type on both sides |
| 5 | `+  -` | `+` joins text if either side is a string |
| 6 | `*  /  %` | `/` gives a whole number when the division is exact |
| 7 | unary `-` | |
| 8 | `**` | right-associative: `2 ** 3 ** 2` is 512; `-2 ** 2` is -4 |

### Control flow

```
when x > 10 then              // conditions must be boolean
    show "big"
orwhen x > 5 then             // any number of orwhen branches
    show "medium"
otherwise                     // optional
    show "small"
end

repeat 3 times                // count must be a whole number
    show "hi"
end

loop i from 1 to 10 step 3    // inclusive; step is optional and may be negative
    show i
end

while x > 0
    make x = x - 1
end
```

### Functions

```
define factorial(n)
    when n <= 1 then
        give 1
    end
    give n * factorial(n - 1)
end

show factorial(5)             // as part of an expression
factorial(5)                  // as a statement: the result is ignored
```

- `define` is only allowed at the top level of a program.
- A function sees **only its own parameters and variables**. Pass globals in as arguments.
- Functions can be called before they are defined and can call each other.
- `give` ends the function immediately. `give` outside a function is an error.
- A function that never uses `give` cannot be used inside an expression.

### Safety limits

| Limit | Value | Error |
|---|---|---|
| Statements executed | 500,000 | `Execution limit … exceeded (infinite loop?)` |
| Function call depth | 100 | `Call depth limit … exceeded (infinite recursion?)` |
| Exponent size | 1000 | `Exponent too large` |

## Grammar

Nexora 2 uses an LL(1) context-free grammar. `{ }` means repeat, `[ ]` means optional, `EOL` is one or more
newlines (or end of file). The same grammar is in the docstring of `interpreter/parser.py`.

```
program     = { statement } EOF
statement   = make | show | when | repeat | loop | while | define | give | call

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
comparison  = arith [ ( "==" | "!=" | "<" | "<=" | ">" | ">=" ) arith ]
arith       = term { ( "+" | "-" ) term }
term        = unary { ( "*" | "/" | "%" ) unary }
unary       = "-" unary | power
power       = primary [ "**" unary ]
primary     = NUMBER | STRING | "yes" | "no"
            | IDENT [ "(" [ args ] ")" ]
            | "(" expr ")"
```

Tokens:

| Token | Pattern |
|---|---|
| `IDENT` | `[a-zA-Z_][a-zA-Z0-9_]*` (unless it is a keyword) |
| `NUMBER` | `[0-9]+(\.[0-9]+)?` |
| `STRING` | `"…"` with the escapes above |
| Keywords | `make show when then orwhen otherwise repeat times loop from to step while define give end and or not yes no` |
| Operators | `+ - * / % ** = == != < <= > >= ( ) ,` |

## How it works

| Stage | File | What it does |
|---|---|---|
| 1. Lexical analysis | `interpreter/lexer.py` | Hand-written single-pass scanner. Turns characters into tokens with line and column. Reports illegal characters, bad numbers and unterminated strings. |
| 2. Syntax analysis | `interpreter/parser.py` | Recursive-descent LL(1) parser, one method per grammar rule, one token of lookahead, no backtracking. Builds the AST. |
| 3. Semantic analysis | `interpreter/semantic.py` | Collects function names first, then checks scopes, argument counts and types. Infers return types and annotates the AST. Reports all errors, not just the first. |
| 4. Execution | `interpreter/interpreter.py` | Tree-walking interpreter. One dictionary per function call, `give` via a return signal, run-time checks where the compiler only knew the type `any`. |

`interpreter/pipeline.py` runs the four stages in order and returns one result.

### Compiler ideas used

| Idea | Where |
|---|---|
| Regular expressions and DFA-style scanning | token patterns, `lexer.py` |
| Context-free grammar, EBNF | `parser.py` docstring |
| Left-recursion removal (operators become loops) | `arith`, `term`, `or_expr`, `and_expr` |
| Left factoring (variable vs. function call) | `primary` |
| Recursive-descent / LL(1) predictive parsing | `parser.py` |
| Abstract syntax tree | `nodes.py` |
| Symbol tables and nested scopes | `semantic.py`, `interpreter.py` |
| Type checking and type inference | `semantic.py` |
| Tree-walking interpretation | `interpreter.py` |

### Complexity (n = input size)

| Stage | Time | Space |
|---|---|---|
| Lexer | O(n) | O(n) tokens |
| Parser | O(t) for t tokens | O(t) AST plus O(d) call stack for nesting depth d |
| Semantic | O(m) for m AST nodes | O(v + f) for v variables and f functions |
| Interpreter | O(steps executed) | O(v + call depth) |

`python benchmark.py` measures the first three on generated programs from about 16,000 to over 500,000 tokens.

## Error messages

Every error has a stage, a line and a column. Examples from `examples/`:

```
parser error at line 3, column 16: Expected 'then' after the condition, found end of line
```
```
semantic error at line 3, column 14: Operator '+' cannot be applied to boolean and number
semantic error at line 4, column 8: The condition of 'when' must be boolean (yes/no), found number
semantic error at line 5, column 10: Undeclared variable 'z' (use 'make' before using it)
```
```
semantic error at line 4, column 10: Undeclared variable 'secret' (functions cannot see global variables; pass it as a parameter)
semantic error at line 9, column 6: Function 'add' expects 2 argument(s), got 1
semantic error at line 10, column 6: Unknown function 'missing' (use 'define' first)
```
```
runtime error at line 3, column 13: Division by zero
```

The web page shows the four stages as a strip (Lexer, Parser, Semantic check, Interpreter) that turns green for
each stage that passed and red for the one that failed.

## Web API

`POST /api/run` with `{"code": "show 1 + 2"}` returns:

| Field | Meaning |
|---|---|
| `success` | `true` if every stage passed |
| `output` | list of printed lines |
| `tokens` | token list (`type`, `lexeme`, `line`, `column`) |
| `ast` | typed syntax tree, or `null` if parsing failed |
| `symbols` | global variables and their types |
| `functions` | each function's parameters and inferred return type |
| `errors` | list of `{stage, message, line, column}` |
| `stages` | `ok`, `failed` or `skipped` for each of the four stages |
| `timings_ms`, `steps` | time per stage and number of statements executed |

`GET /api/examples` lists the programs in `examples/`.

## Project structure

```
Nexora/
├── interpreter/
│   ├── __init__.py        package exports
│   ├── tokens.py          Token class, keywords, operator tables
│   ├── errors.py          LexerError, ParserError, SemanticError, NexoraRuntimeError
│   ├── lexer.py           characters -> tokens
│   ├── nodes.py           AST node classes
│   ├── parser.py          tokens -> AST (grammar in the docstring)
│   ├── semantic.py        scopes, types, function table
│   ├── interpreter.py     runs the AST
│   └── pipeline.py        run(source): all four stages in one call
├── templates/index.html   web page
├── static/                style.css, script.js
├── examples/              sample programs (.nex)
├── tests/test_nexora.py   86 unit tests
├── docs/DESIGN.md         design notes for the report
├── app.py                 Flask server and JSON API
├── cli.py                 command-line runner
├── benchmark.py           scaling measurements
├── requirements.txt
└── .gitignore
```

## Testing

```bash
python -m unittest discover -v
```

The suite covers the lexer (tokens, positions, error cases), the parser (precedence, associativity, every syntax
error), execution of every statement type, 20 semantic checks and the run-time safety limits.

## Known limitations

- No lists, dictionaries, user input or file access
- One statement per line; `define` only at the top level
- Functions cannot read global variables (by design)
- A variable cannot change type after its first `make`
- Comparisons do not chain: `1 < 2 < 3` is a syntax error
- The development server is for local use only; do not expose it publicly

## Team

| Member | Responsibility |
|---|---|
| [Name] | Lexer and tokens |
| [Name] | Parser and grammar |
| [Name] | Semantic analysis and interpreter |
| [Name] | Web interface, testing and report |

## Academic declaration

This project was developed for the Compilation Techniques course (COMP6062001).

- **Generative AI use:** [describe exactly how AI assistance was used, for example code generation, design
  discussion, test ideas, and which parts the team reviewed, tested and modified]
- **External sources:** [list any code, libraries, papers or course materials that were used]
- **Libraries:** Python standard library; Flask (web server only). The lexer, parser, semantic analyser and
  interpreter use no parsing libraries.