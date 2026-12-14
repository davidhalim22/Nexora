# Nexora

**Nexora** is a small programming language with an interpreter written in Python. It was developed for the *Compilation Techniques* final project to demonstrate how the main stages of a compiler work together.

```text
Source Code
    ↓
Lexer
    ↓
Tokens
    ↓
Parser
    ↓
Abstract Syntax Tree (AST)
    ↓
Semantic Analyzer
    ↓
Typed AST
    ↓
Interpreter
    ↓
Output
```

The lexer, recursive-descent parser, symbol tables, type checker, and tree-walking interpreter are implemented by hand. Nexora also provides a Flask web interface where users can write programs, execute them, and inspect the intermediate results.

## Table of Contents

- [Features](#features)
- [Installation and Quick Start](#installation-and-quick-start)
- [Running Nexora](#running-nexora)
- [Example Program](#example-program)
- [Language Guide](#language-guide)
- [Grammar and Tokens](#grammar-and-tokens)
- [Compiler Architecture](#compiler-architecture)
- [Error Handling](#error-handling)
- [Web API](#web-api)
- [Project Structure](#project-structure)
- [Testing and Benchmarking](#testing-and-benchmarking)
- [Known Limitations](#known-limitations)
- [Team](#team)
- [Academic Declaration](#academic-declaration)

---

## Features

Nexora supports the following language and compiler features:

### Programming Language

- Variables declared using `make` and output using `show`.
- Number, string, and boolean values (`yes` / `no`).
- Arithmetic, comparison, and logical operators.
- Conditional statements using `when`, `orwhen`, and `otherwise`.
- Three types of loops: `repeat`, `loop`, and `while`.
- Functions with parameters and return values.
- Recursive functions and calls before function definitions.
- Single-line comments using `//`.

### Compiler and Interpreter

- Hand-written, single-pass lexical analyzer.
- Recursive-descent LL(1) parser.
- Abstract Syntax Tree (AST) generation.
- Semantic analysis with symbol tables and scope checking.
- Function argument-count validation.
- Type checking and return-type inference.
- Multiple semantic errors reported together, including line and column information.
- Tree-walking interpreter for program execution.

### Execution Safety

Nexora includes safety limits to help prevent:

- Infinite loops.
- Excessive recursive function calls.
- Extremely large exponent calculations.

---

## Installation and Quick Start

Nexora requires **Python 3.10 or newer**.

### 1. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment:

```bash
# Windows PowerShell
.\venv\Scripts\Activate.ps1

# macOS / Linux
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Start the Web Interface

```bash
python app.py
```

Open the following address in your browser:

```text
http://127.0.0.1:5000
```

---

## Running Nexora

Nexora can be used through the web interface or command-line interface.

### Web Interface

```bash
python app.py
```

The web interface allows users to:

- Write and edit Nexora programs.
- Execute source code.
- View program output.
- Inspect the generated tokens and AST.
- View symbol table information.
- Check the status of each compilation stage.

### Command-Line Interface

Run a Nexora program:

```bash
python cli.py examples/showcase.nex
```

Additional options:

```bash
python cli.py examples/showcase.nex --tokens
python cli.py examples/showcase.nex --ast
```

| Option | Description |
|---|---|
| `--tokens` | Displays the token stream. |
| `--ast` | Displays the typed AST as JSON. |

### Run Tests

```bash
python -m unittest discover -v
```

### Run Benchmark

```bash
python benchmark.py
```

---

## Example Program

The following program demonstrates functions, variables, loops, arithmetic operations, and conditional statements.

```text
// Calculate squares and check a score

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

**Output:**

```text
Sum of squares: 55
Grade B
```

---

## Language Guide

This section introduces Nexora's syntax, data types, operators, control flow, and functions.

### 1. Basic Syntax

| Feature | Syntax | Description |
|---|---|---|
| Comment | `// text` | Continues to the end of the line. |
| Variable | `make x = 5` | Declares a variable. |
| Output | `show a, b, c` | Displays values separated by single spaces. |
| Types | `number`, `string`, `boolean` | Supported data types. |
| Boolean | `yes`, `no` | Boolean values. |
| String | `"hello\n"` | Text with supported escape sequences. |

**Syntax rules:**

- One statement per line.
- Keywords must be lowercase. For example, `SHOW` is an ordinary identifier, not a keyword.
- A variable's type is fixed by its first `make` declaration.

Supported string escape sequences:

| Escape | Meaning |
|---|---|
| `\n` | New line |
| `\t` | Tab |
| `\"` | Double quotation mark |
| `\\` | Backslash |

### 2. Operators

Operators are evaluated according to the following precedence, from lowest to highest.

| Level | Operators | Description |
|---|---|---|
| 1 | `or` | Logical OR (short-circuit). |
| 2 | `and` | Logical AND (short-circuit). |
| 3 | `not` | Logical NOT. |
| 4 | `==`, `!=`, `<`, `<=`, `>`, `>=` | Comparison operators. |
| 5 | `+`, `-` | Addition and subtraction. |
| 6 | `*`, `/`, `%` | Multiplication, division, and modulo. |
| 7 | Unary `-` | Negation. |
| 8 | `**` | Exponentiation (right-associative). |

Additional operator behavior:

- `==` requires both operands to have the same type.
- `+` joins text if either operand is a string.
- `/` produces a whole number when the division is exact.
- Exponentiation is right-associative.

For example:

```text
show 2 ** 3 ** 2
show -2 ** 2
```

Output:

```text
512
-4
```

### 3. Conditional Statements

Nexora uses `when`, `orwhen`, and `otherwise` for conditional execution.

```text
when x > 10 then
    show "big"
orwhen x > 5 then
    show "medium"
otherwise
    show "small"
end
```

- `when` begins a conditional statement.
- `orwhen` adds another condition.
- `otherwise` is an optional fallback branch.
- Conditions must evaluate to boolean values.

### 4. Loops

Nexora supports three types of loops.

**Repeat loop**

Executes a block a specified number of times. The count must be a whole number.

```text
repeat 3 times
    show "hi"
end
```

**Counted loop**

Executes a block using a loop variable and a numeric range.

```text
loop i from 1 to 10 step 3
    show i
end
```

- The range is inclusive.
- The `step` value is optional.
- The step may be negative.

**While loop**

Repeats a block while its condition remains true.

```text
while x > 0
    make x = x - 1
end
```

### 5. Functions

Functions are declared using `define` and return values using `give`.

```text
define factorial(n)
    when n <= 1 then
        give 1
    end

    give n * factorial(n - 1)
end

show factorial(5)
```

Functions support parameters, return values, recursion, and calls before their definitions.

**Function rules:**

- `define` is only allowed at the top level of a program.
- A function can access only its own parameters and local variables. Global variables must be passed as arguments.
- Functions can call other functions, including functions defined later.
- `give` immediately ends the function and returns its value.
- Using `give` outside a function is an error.
- A function that never uses `give` cannot be used inside an expression.

A function can also be called as a statement when its return value is not needed:

```text
factorial(5)
```

### 6. Execution Safety Limits

Nexora applies the following limits during execution:

| Limit | Value | Purpose |
|---|---:|---|
| Executed statements | 500,000 | Helps prevent infinite loops. |
| Function call depth | 100 | Helps prevent infinite recursion. |
| Exponent size | 1,000 | Prevents excessively large calculations. |

Exceeding a limit produces a runtime error.

---

## Grammar and Tokens

Nexora uses an **LL(1) context-free grammar** for syntax analysis.

Grammar notation:

- `{ }` means zero or more repetitions.
- `[ ]` means an optional element.
- `EOL` means one or more newlines or the end of the file.
- `EOF` means the end of the input.

The grammar is also documented in the docstring of `interpreter/parser.py`.

### Grammar

```text
program     = { statement } EOF

statement   = make | show | when | repeat | loop | while | define | give | call

make        = "make" IDENT "=" expr EOL
show        = "show" expr { "," expr } EOL

when        = "when" expr "then" EOL block
              { "orwhen" expr "then" EOL block }
              [ "otherwise" EOL block ] "end" EOL

repeat      = "repeat" expr "times" EOL block "end" EOL

loop        = "loop" IDENT "from" expr "to" expr
              [ "step" expr ] EOL block "end" EOL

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

### Token Definitions

| Token | Pattern or Description |
|---|---|
| `IDENT` | `[a-zA-Z_][a-zA-Z0-9_]*`, unless it is a keyword. |
| `NUMBER` | `[0-9]+(\.[0-9]+)?` |
| `STRING` | Double-quoted text with supported escape sequences. |
| Keywords | `make`, `show`, `when`, `then`, `orwhen`, `otherwise`, `repeat`, `times`, `loop`, `from`, `to`, `step`, `while`, `define`, `give`, `end`, `and`, `or`, `not`, `yes`, `no`. |
| Operators | `+`, `-`, `*`, `/`, `%`, `**`, `=`, `==`, `!=`, `<`, `<=`, `>`, `>=`. |
| Punctuation | `(`, `)`, `,`. |

---

## Compiler Architecture

Nexora processes source code through four main stages. Each stage performs a specific task before passing its result to the next stage.

### 1. Lexical Analysis

**File:** `interpreter/lexer.py`

The lexer reads source code character by character and converts it into tokens.

Its responsibilities include:

- Recognizing keywords, identifiers, numbers, strings, and operators.
- Tracking line and column positions.
- Detecting illegal characters and malformed numbers.
- Detecting unterminated strings.

The lexer uses a hand-written, single-pass scanning approach.

### 2. Syntax Analysis

**File:** `interpreter/parser.py`

The parser receives tokens from the lexer and checks whether they follow Nexora's grammar.

It uses a recursive-descent LL(1) parsing approach:

- Each grammar rule is represented by a parser method.
- Parsing uses one token of lookahead.
- The parser does not use backtracking.
- A successful parse produces an Abstract Syntax Tree (AST).

### 3. Semantic Analysis

**File:** `interpreter/semantic.py`

The semantic analyzer checks whether a syntactically valid program follows Nexora's semantic rules.

Its responsibilities include:

- Collecting function declarations.
- Checking variable scopes and declarations.
- Validating function calls and argument counts.
- Checking operand and expression types.
- Inferring function return types.
- Annotating the AST with type information.

The semantic analyzer reports all detected semantic errors rather than stopping at the first one.

### 4. Interpretation

**File:** `interpreter/interpreter.py`

The interpreter executes the typed AST.

Its responsibilities include:

- Evaluating expressions.
- Executing statements.
- Managing variables and function calls.
- Handling function returns through `give`.
- Performing runtime checks when the compiler only knows a value's type as `any`.

Each function call uses its own variable dictionary.

### Compilation Pipeline

**File:** `interpreter/pipeline.py`

The pipeline connects all four stages and runs them in order:

1. Lexical analysis.
2. Syntax analysis.
3. Semantic analysis.
4. Interpretation.

It provides the `run(source)` entry point and returns the result of processing the program.

### Compiler Concepts Demonstrated

| Concept | Implementation |
|---|---|
| Regular expressions and DFA-style scanning | Token patterns in `lexer.py`. |
| Context-free grammar and EBNF | Grammar documented in `parser.py`. |
| Left-recursion removal | Operator parsing loops. |
| Left factoring | Variable and function-call handling in `primary`. |
| Recursive-descent LL(1) parsing | `parser.py`. |
| Abstract Syntax Tree | `nodes.py`. |
| Symbol tables and scopes | `semantic.py` and `interpreter.py`. |
| Type checking and inference | `semantic.py`. |
| Tree-walking interpretation | `interpreter.py`. |

### Complexity Analysis

Let:

- `n` = source input size.
- `t` = number of tokens.
- `m` = number of AST nodes.
- `d` = nesting depth.
- `v` = number of variables.
- `f` = number of functions.

| Stage | Time Complexity | Space Complexity |
|---|---|---|
| Lexer | O(n) | O(n) for tokens. |
| Parser | O(t) | O(t) for AST, plus O(d) call stack. |
| Semantic Analyzer | O(m) | O(v + f). |
| Interpreter | O(steps executed) | O(v + call depth). |

The benchmark script measures the first three stages using generated programs ranging from approximately 16,000 to over 500,000 tokens.

---

## Error Handling

Nexora reports errors with their compilation stage, line number, and column number.

Errors are grouped into four categories:

| Error Type | Description |
|---|---|
| Lexer | Invalid characters, malformed numbers, and unterminated strings. |
| Parser | Source code that does not follow the grammar. |
| Semantic | Invalid variable usage, incompatible types, and incorrect function calls. |
| Runtime | Problems encountered during program execution. |

### Error Examples

**Parser error**

```text
parser error at line 3, column 16:
Expected 'then' after the condition, found end of line
```

**Semantic errors**

```text
semantic error at line 3, column 14:
Operator '+' cannot be applied to boolean and number

semantic error at line 4, column 8:
The condition of 'when' must be boolean (yes/no), found number

semantic error at line 5, column 10:
Undeclared variable 'z' (use 'make' before using it)
```

**Function-related errors**

```text
semantic error at line 4, column 10:
Undeclared variable 'secret' (functions cannot see global variables; pass it as a parameter)

semantic error at line 9, column 6:
Function 'add' expects 2 argument(s), got 1

semantic error at line 10, column 6:
Unknown function 'missing' (use 'define' first)
```

**Runtime error**

```text
runtime error at line 3, column 13:
Division by zero
```

The web interface displays the four compilation stages as a status strip:

- Lexer
- Parser
- Semantic check
- Interpreter

A stage turns green when it passes and red when it fails. Stages that cannot run because an earlier stage failed are marked as skipped.

---

## Web API

Nexora provides a JSON API through its Flask application.

### Run a Program

**Endpoint:**

```http
POST /api/run
```

**Request body:**

```json
{
  "code": "show 1 + 2"
}
```

### Response Fields

| Field | Description |
|---|---|
| `success` | `true` if every stage passed. |
| `output` | List of printed output lines. |
| `tokens` | Token list containing type, lexeme, line, and column. |
| `ast` | Typed syntax tree, or `null` if parsing failed. |
| `symbols` | Global variables and their types. |
| `functions` | Function parameters and inferred return types. |
| `errors` | Error list containing stage, message, line, and column. |
| `stages` | Status of each stage: `ok`, `failed`, or `skipped`. |
| `timings_ms` | Execution time for each stage. |
| `steps` | Number of statements executed. |

### List Available Examples

**Endpoint:**

```http
GET /api/examples
```

Returns the available example programs from the `examples/` directory.

---

## Project Structure

```text
Nexora/
├── interpreter/
│   ├── __init__.py        package exports
│   ├── tokens.py          Token class, keywords, operator tables
│   ├── errors.py          LexerError, ParserError, SemanticError, NexoraRuntimeError
│   ├── lexer.py           characters → tokens
│   ├── nodes.py           AST node classes
│   ├── parser.py          tokens → AST
│   ├── semantic.py        scopes, types, function table
│   ├── interpreter.py     executes the AST
│   └── pipeline.py        run(source): all four stages
│
├── templates/
│   └── index.html         web interface
│
├── static/
│   ├── style.css          interface styling
│   └── script.js          interface behavior
│
├── examples/              sample Nexora programs
├── tests/
│   └── test_nexora.py     86 unit tests
│
├── docs/
│   └── DESIGN.md          design notes for the report
│
├── app.py                 Flask server and JSON API
├── cli.py                 command-line runner
├── benchmark.py           performance measurements
├── requirements.txt       project dependencies
├── README.md
└── .gitignore
```

---

## Testing and Benchmarking

### Unit Tests

Run the complete test suite:

```bash
python -m unittest discover -v
```

The suite contains **86 unit tests** covering:

- Lexer token recognition, source positions, and error cases.
- Parser precedence, associativity, and syntax errors.
- Execution of supported statement types.
- Semantic checks, including scopes, types, and functions.
- Runtime safety limits.

### Benchmarking

Run the benchmark script:

```bash
python benchmark.py
```

The benchmark measures the processing time of the first three compiler stages using generated programs of increasing sizes, from approximately 16,000 to over 500,000 tokens.

---

## Known Limitations

Nexora is an educational programming language and does not aim to support every feature of a general-purpose language.

Current limitations include:

- No lists, dictionaries, user input, or file access.
- One statement per line.
- Function definitions are only allowed at the top level.
- Functions cannot access global variables directly.
- Variables cannot change type after their first declaration.
- Chained comparisons such as `1 < 2 < 3` are not supported.
- The Flask development server is intended for local use only and should not be exposed publicly.

---

## Team

| Member | Responsibility |
|---|---|
| [Name] | Lexer and tokens |
| [Name] | Parser and grammar |
| [Name] | Semantic analysis and interpreter |
| [Name] | Web interface, testing, and report |

---

## Academic Declaration

This project was developed for the *Compilation Techniques* course (COMP6062001).

- **Generative AI use:** [Describe exactly how AI assistance was used, including code generation, design discussions, test ideas, and which parts the team reviewed, tested, and modified.]
- **External sources:** [List any external code, libraries, papers, or course materials used.]
- **Libraries:** Python standard library and Flask (web server only). The lexer, parser, semantic analyzer, and interpreter use no external parsing libraries.