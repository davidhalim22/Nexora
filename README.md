# Nexora

Nexora is a small programming language with a Python-based interpreter, developed as a final project for the **Compilation Techniques** course (COMP6062001).

The project demonstrates the main stages of a language-processing system, from reading source code to executing a program.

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
Program Output
```

The lexer, recursive-descent parser, semantic analyzer, symbol tables, type checker, and tree-walking interpreter are implemented manually. Nexora also provides a Flask-based web interface for writing, executing, and inspecting programs.

---

## Table of Contents

1. [Features](#features)
2. [Requirements](#requirements)
3. [Installation and Setup](#installation-and-setup)
4. [Running Nexora](#running-nexora)
5. [Writing Your First Program](#writing-your-first-program)
6. [Language Reference](#language-reference)
7. [Grammar and Tokens](#grammar-and-tokens)
8. [Compiler Architecture](#compiler-architecture)
9. [Error Handling](#error-handling)
10. [Web API](#web-api)
11. [Project Structure](#project-structure)
12. [Testing](#testing)
13. [Benchmarking](#benchmarking)
14. [Known Limitations](#known-limitations)
15. [Team](#team)
16. [Academic Declaration](#academic-declaration)

---

## 1. Features

### Programming Language
- Variables declared using `make`.
- Output statements using `show`.
- Number, string, and boolean data types.
- Arithmetic, comparison, and logical operators.
- Conditional statements using `when`, `orwhen`, and `otherwise`.
- Repetition using `repeat`, `loop`, and `while`.
- User-defined functions with parameters and return values.
- Recursive function calls.
- Function calls before their definitions.
- Comments using `//`.

### Compiler
- Hand-written lexical analyzer.
- Recursive-descent LL(1) parser.
- Abstract Syntax Tree (AST) generation.
- Semantic analysis and symbol tables.
- Variable scope checking.
- Function argument-count validation.
- Type checking and return-type inference.
- Multiple semantic errors reported in one analysis.
- Line and column information in error messages.

### Execution Safety
Nexora includes execution limits to help prevent:
- Infinite loops.
- Excessive recursive function calls.
- Extremely large exponent calculations.

---

## 2. Requirements

| Requirement | Version |
|---|---|
| Python | 3.10 or newer |
| pip | Python package installer |
| Flask | Installed through `requirements.txt` |

The lexer, parser, semantic analyzer, and interpreter are implemented in Python without external parsing libraries.

---

## 3. Installation and Setup

### Step 1: Get the Project

Download or clone the Nexora project and navigate to its root directory.

```bash
cd Nexora
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment:

**Windows PowerShell**
```powershell
.\venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 4. Running Nexora

Nexora provides three main ways to interact with the project.

### 4.1 Web Interface

Start the Flask application:

```bash
python app.py
```

Open the following address in your browser:

```text
http://127.0.0.1:5000
```

The web interface allows users to:
- Write and edit Nexora source code.
- Execute programs.
- View program output.
- Inspect generated tokens.
- Inspect the syntax tree.
- View symbol and function information.
- Check the status of each compilation stage.

### 4.2 Command-Line Interface

Execute a Nexora source file:

```bash
python cli.py examples/showcase.nex
```

Additional options:

| Command | Description |
|---|---|
| `python cli.py examples/showcase.nex` | Execute a program |
| `python cli.py examples/showcase.nex --tokens` | Display the token stream |
| `python cli.py examples/showcase.nex --ast` | Display the typed AST as JSON |

### 4.3 Unit Tests

Run the test suite:

```bash
python -m unittest discover -v
```

### 4.4 Benchmark

Run the benchmark:

```bash
python benchmark.py
```

---

## 5. Writing Your First Program

The following example demonstrates variables, functions, loops, arithmetic operations, and conditional statements.

```text
// Calculate the sum of squares

define square(n)
    give n ** 2
end

make total = 0

loop i from 1 to 5
    make total = total + square(i)
end

show "Sum of squares:", total

// Check the score

make score = 72

when score >= 90 then
    show "Grade A"
orwhen score >= 70 then
    show "Grade B"
otherwise
    show "Grade C"
end
```

**Expected output:**

```text
Sum of squares: 55
Grade B
```

---

## 6. Language Reference

### 6.1 Basic Syntax

| Feature | Syntax | Description |
|---|---|---|
| Comment | `// text` | Comment until the end of the line |
| Variable | `make x = 5` | Declares a variable |
| Output | `show x` | Displays a value |
| Number | `10`, `3.14` | Numeric values |
| String | `"Hello"` | Text value |
| Boolean | `yes`, `no` | Boolean values |

Important rules:
- Each statement must be written on a separate line.
- Keywords must be lowercase.
- Variables cannot change type after their first declaration.

### 6.2 Data Types

| Type | Description | Example |
|---|---|---|
| `number` | Numeric values | `10`, `3.14` |
| `string` | Text values | `"Hello"` |
| `boolean` | True or false values | `yes`, `no` |

Supported string escape sequences:

| Escape | Meaning |
|---|---|
| `\n` | New line |
| `\t` | Tab |
| `\"` | Double quotation mark |
| `\\` | Backslash |

### 6.3 Operators

Operators are evaluated according to the following precedence, from lowest to highest.

| Precedence | Operators | Description |
|---|---|---|
| 1 | `or` | Logical OR |
| 2 | `and` | Logical AND |
| 3 | `not` | Logical NOT |
| 4 | `==`, `!=`, `<`, `<=`, `>`, `>=` | Comparison |
| 5 | `+`, `-` | Addition and subtraction |
| 6 | `*`, `/`, `%` | Multiplication, division, and modulo |
| 7 | Unary `-` | Negative value |
| 8 | `**` | Exponentiation |

Additional behavior:
- `and` and `or` use short-circuit evaluation.
- `==` requires both operands to have the same type.
- `+` can concatenate strings when either operand is a string.
- `/` produces a whole number when the division is exact.
- Exponentiation is right-associative.

### 6.4 Variables and Output

Variables are declared using `make`.

```text
make name = "Nexora"
make age = 20

show name
show "Age:", age
```

Multiple values can be displayed in one `show` statement. Values are separated by spaces.

### 6.5 Conditional Statements

Nexora uses `when`, `orwhen`, and `otherwise`.

```text
make score = 85

when score >= 90 then
    show "Excellent"
orwhen score >= 70 then
    show "Good"
otherwise
    show "Needs improvement"
end
```

Rules:
- `when` begins a conditional statement.
- `orwhen` adds another condition.
- `otherwise` provides an optional fallback.
- Conditions must evaluate to boolean values.
- Every conditional statement must end with `end`.

### 6.6 Loops

Nexora supports three types of loops.

**Repeat loop**

```text
repeat 3 times
    show "Hello"
end
```

Executes a block a specified number of times. The repetition count must be a whole number.

**Counted loop**

```text
loop i from 1 to 10 step 2
    show i
end
```

Executes a block using a loop variable and numeric range.

- The range is inclusive.
- The `step` value is optional.
- The step may be negative.

**While loop**

```text
make x = 5

while x > 0
    show x
    make x = x - 1
end
```

Repeats a block while its condition is true.

### 6.7 Functions

Functions are declared using `define` and return values using `give`.

```text
define add(a, b)
    give a + b
end

show add(5, 3)
```

Functions support:
- Parameters.
- Return values.
- Recursive calls.
- Calls before their definitions.
- Calls to other functions.

**Recursive function example:**

```text
define factorial(n)
    when n <= 1 then
        give 1
    end

    give n * factorial(n - 1)
end

show factorial(5)
```

Function rules:
- Function definitions are only allowed at the top level.
- Functions can access their parameters and local variables.
- Functions cannot access global variables directly. Global values must be passed as arguments.
- `give` immediately ends the function and returns its value.
- Using `give` outside a function is an error.
- A function that never uses `give` cannot be used inside an expression.

### 6.8 Execution Safety Limits

| Limit | Maximum | Purpose |
|---|---:|---|
| Executed statements | 500,000 | Helps prevent infinite loops |
| Function call depth | 100 | Helps prevent infinite recursion |
| Exponent size | 1,000 | Prevents excessively large exponent calculations |

Exceeding a limit produces a runtime error.

---

## 7. Grammar and Tokens

Nexora uses an **LL(1) context-free grammar** for syntax analysis.

Grammar notation:
- `{ }` means zero or more repetitions.
- `[ ]` means an optional element.
- `EOL` means one or more newlines or the end of the file.
- `EOF` means the end of the input.

### 7.1 Grammar

```text
program     = { statement } EOF

statement   = make | show | when | repeat | loop
            | while | define | give | call

make        = "make" IDENT "=" expr EOL

show        = "show" expr { "," expr } EOL

when        = "when" expr "then" EOL block
              { "orwhen" expr "then" EOL block }
              [ "otherwise" EOL block ]
              "end" EOL

repeat      = "repeat" expr "times" EOL block "end" EOL

loop        = "loop" IDENT "from" expr "to" expr
              [ "step" expr ] EOL block "end" EOL

while       = "while" expr EOL block "end" EOL

define      = "define" IDENT "(" [ params ] ")" EOL
              block "end" EOL

give        = "give" expr EOL

call        = IDENT "(" [ args ] ")" EOL

block       = { statement }

params      = IDENT { "," IDENT }

args        = expr { "," expr }

expr        = or_expr

or_expr     = and_expr { "or" and_expr }

and_expr    = not_expr { "and" not_expr }

not_expr    = "not" not_expr | comparison

comparison  = arith [ ( "==" | "!=" | "<" | "<="
                       | ">" | ">=" ) arith ]

arith       = term { ( "+" | "-" ) term }

term        = unary { ( "*" | "/" | "%" ) unary }

unary       = "-" unary | power

power       = primary [ "**" unary ]

primary     = NUMBER | STRING | "yes" | "no"
            | IDENT [ "(" [ args ] ")" ]
            | "(" expr ")"
```

### 7.2 Token Definitions

| Token | Pattern or Description |
|---|---|
| `IDENT` | `[a-zA-Z_][a-zA-Z0-9_]*`, unless it is a keyword |
| `NUMBER` | `[0-9]+(\.[0-9]+)?` |
| `STRING` | Double-quoted text with supported escape sequences |
| Keywords | `make`, `show`, `when`, `then`, `orwhen`, `otherwise`, `repeat`, `times`, `loop`, `from`, `to`, `step`, `while`, `define`, `give`, `end`, `and`, `or`, `not`, `yes`, `no` |
| Operators | `+`, `-`, `*`, `/`, `%`, `**`, `=`, `==`, `!=`, `<`, `<=`, `>`, `>=` |
| Punctuation | `(`, `)`, `,` |

---

## 8. Compiler Architecture

Nexora processes source code through four main stages.

### 8.1 Lexical Analysis

**File:** `interpreter/lexer.py`

The lexer reads source code character by character and converts it into tokens.

Responsibilities:
- Recognizing keywords, identifiers, numbers, strings, and operators.
- Tracking line and column positions.
- Detecting illegal characters.
- Detecting malformed numbers.
- Detecting unterminated strings.

The lexer uses a hand-written, single-pass scanning approach.

### 8.2 Syntax Analysis

**File:** `interpreter/parser.py`

The parser receives tokens from the lexer and checks whether they follow Nexora's grammar.

It uses recursive-descent LL(1) parsing:
- Each grammar rule is represented by a parser method.
- Parsing uses one token of lookahead.
- The parser does not use backtracking.
- A successful parse produces an Abstract Syntax Tree (AST).

### 8.3 Semantic Analysis

**File:** `interpreter/semantic.py`

The semantic analyzer checks whether a syntactically valid program follows Nexora's semantic rules.

Responsibilities:
- Collecting function declarations.
- Managing variable scopes.
- Checking variable declarations and usage.
- Validating function calls and argument counts.
- Checking operand and expression types.
- Checking conditional expressions.
- Inferring function return types.
- Annotating the AST with type information.

The semantic analyzer can report multiple errors in one analysis.

### 8.4 Interpretation

**File:** `interpreter/interpreter.py`

The interpreter executes the AST.

Responsibilities:
- Evaluating expressions.
- Executing statements.
- Managing variables and function calls.
- Handling return values through `give`.
- Performing runtime checks when a value's type is only known as `any`.

Each function call uses its own variable dictionary.

### 8.5 Pipeline

**File:** `interpreter/pipeline.py`

The pipeline connects the four stages and executes them in the correct order.

It provides the `run(source)` entry point:

1. Lexical analysis.
2. Syntax analysis.
3. Semantic analysis.
4. Interpretation.

### 8.6 Compiler Concepts Demonstrated

| Compiler Concept | Implementation |
|---|---|
| Regular expressions and DFA-style scanning | Token patterns in `lexer.py` |
| Context-free grammar and EBNF | Grammar documentation in `parser.py` |
| Left-recursion removal | Operator parsing loops |
| Left factoring | Identifier handling in `primary` |
| Recursive-descent parsing | `parser.py` |
| LL(1) predictive parsing | One-token lookahead |
| Abstract Syntax Tree | `nodes.py` |
| Symbol tables and scopes | `semantic.py` and `interpreter.py` |
| Type checking and inference | `semantic.py` |
| Tree-walking interpretation | `interpreter.py` |

### 8.7 Complexity Analysis

Let:
- `n` represent the source input size.
- `t` represent the number of tokens.
- `m` represent the number of AST nodes.
- `d` represent nesting or call depth.
- `v` represent the number of variables.
- `f` represent the number of functions.

| Stage | Time Complexity | Space Complexity |
|---|---|---|
| Lexer | O(n) | O(n) for tokens |
| Parser | O(t) | O(t) for AST, plus O(d) call stack |
| Semantic Analyzer | O(m) | O(v + f) |
| Interpreter | O(steps executed) | O(v + call depth) |

The benchmark script measures processing time using generated programs of increasing sizes.

---

## 9. Error Handling

Nexora reports errors with information about the compilation stage, line number, and column number.

Errors are grouped into four categories:

- **Lexer errors:** Invalid characters, malformed numbers, and unterminated strings.
- **Parser errors:** Source code that does not follow the grammar.
- **Semantic errors:** Invalid variable usage, incompatible types, and incorrect function calls.
- **Runtime errors:** Problems encountered during program execution.

### 9.1 Parser Error Example

```text
parser error at line 3, column 16:
Expected 'then' after the condition, found end of line
```

### 9.2 Semantic Error Examples

```text
semantic error at line 3, column 14:
Operator '+' cannot be applied to boolean and number

semantic error at line 4, column 8:
The condition of 'when' must be boolean (yes/no), found number

semantic error at line 5, column 10:
Undeclared variable 'z' (use 'make' before using it)
```

Function-related errors:

```text
semantic error at line 4, column 10:
Undeclared variable 'secret' (functions cannot see global variables; pass it as a parameter)

semantic error at line 9, column 6:
Function 'add' expects 2 argument(s), got 1

semantic error at line 10, column 6:
Unknown function 'missing' (use 'define' first)
```

### 9.3 Runtime Error Example

```text
runtime error at line 3, column 13:
Division by zero
```

### 9.4 Web Interface Error Display

The web interface displays the four compilation stages as a status strip:

1. Lexer
2. Parser
3. Semantic check
4. Interpreter

A stage turns green when it passes and red when it fails. Stages that cannot run because an earlier stage failed are marked as skipped.

---

## 10. Web API

Nexora provides a JSON API through its Flask application.

### 10.1 Run a Program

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

### 10.2 Response Fields

| Field | Description |
|---|---|
| `success` | `true` if every stage passed |
| `output` | List of printed output lines |
| `tokens` | Token information, including type, lexeme, line, and column |
| `ast` | Typed syntax tree, or `null` if parsing failed |
| `symbols` | Global variables and their types |
| `functions` | Function parameters and inferred return types |
| `errors` | Error information, including stage, message, line, and column |
| `stages` | Status of each stage: `ok`, `failed`, or `skipped` |
| `timings_ms` | Execution time for each stage |
| `steps` | Number of statements executed |

### 10.3 List Available Examples

**Endpoint:**

```http
GET /api/examples
```

This endpoint lists the example programs available in the `examples/` directory.

---

## 11. Project Structure

```text
Nexora/
│
├── interpreter/
│   ├── __init__.py
│   ├── tokens.py
│   ├── errors.py
│   ├── lexer.py
│   ├── nodes.py
│   ├── parser.py
│   ├── semantic.py
│   ├── interpreter.py
│   └── pipeline.py
│
├── templates/
│   └── index.html
│
├── static/
│   ├── style.css
│   └── script.js
│
├── examples/
│   └── sample Nexora programs
│
├── tests/
│   ├── test_nexora.py
│   └── benchmark.py
│
├── docs/
│   └── DESIGN.md
│
├── app.py
├── cli.py
├── benchmark.py
├── requirements.txt
├── README.md
└── .gitignore
```

### Main Files and Directories

| File or Directory | Purpose |
|---|---|
| `interpreter/` | Contains the compiler and interpreter implementation |
| `tokens.py` | Defines token structures, keywords, and operator tables |
| `errors.py` | Defines lexer, parser, semantic, and runtime errors |
| `lexer.py` | Converts source characters into tokens |
| `nodes.py` | Defines AST node classes |
| `parser.py` | Converts tokens into an AST |
| `semantic.py` | Performs scope analysis, type checking, and function analysis |
| `interpreter.py` | Executes the AST |
| `pipeline.py` | Connects all four processing stages |
| `templates/` | Contains the HTML web interface |
| `static/` | Contains CSS and JavaScript files |
| `examples/` | Contains sample Nexora programs |
| `tests/` | Contains unit tests and benchmark-related code |
| `docs/DESIGN.md` | Contains additional design documentation |
| `app.py` | Runs the Flask server and provides the JSON API |
| `cli.py` | Provides the command-line interface |
| `benchmark.py` | Measures performance using generated programs |
| `requirements.txt` | Lists project dependencies |

---

## 12. Testing

Nexora includes a unit test suite to verify the behavior of its language-processing stages.

Run all tests:

```bash
python -m unittest discover -v
```

The test suite covers:

| Test Area | Coverage |
|---|---|
| Lexer | Token recognition, source positions, and lexical errors |
| Parser | Operator precedence, associativity, grammar rules, and syntax errors |
| Execution | Behavior of supported statement types |
| Semantic Analysis | Variable scopes, type checking, and function validation |
| Runtime | Execution safety limits and runtime errors |

The project README identifies the suite as containing 86 unit tests.

---

## 13. Benchmarking

Nexora includes a benchmark script to evaluate how processing time changes as program size increases.

Run the benchmark:

```bash
python benchmark.py
```

The script generates increasingly large programs and measures the performance of the compiler stages.

The generated programs range from approximately 16,000 to over 500,000 tokens.

The purpose of benchmarking is to observe how the processing stages scale as the input program becomes larger.

---

## 14. Known Limitations

Nexora is a small educational programming language and does not aim to provide every feature found in general-purpose languages.

Current limitations include:

- No lists or dictionaries.
- No user input or file access.
- One statement per line.
- Function definitions are only allowed at the top level.
- Functions cannot access global variables directly.
- Variables cannot change type after their first declaration.
- Chained comparisons such as `1 < 2 < 3` are not supported.
- The Flask development server is intended for local use only and should not be exposed publicly.

---

## 15. Team

| Member | Responsibility |
|---|---|
| [Name] | Lexer and tokens |
| [Name] | Parser and grammar |
| [Name] | Semantic analysis and interpreter |
| [Name] | Web interface, testing, and report |

---

## 16. Academic Declaration

This project was developed for the **Compilation Techniques** course (COMP6062001).

### Generative AI Use

[Describe accurately how generative AI tools were used, including assistance with code generation, design discussions, test ideas, or documentation. Specify which parts were reviewed, tested, and modified by the team.]

### External Sources

[List any external code, libraries, papers, documentation, or course materials used during development.]

### Libraries

The project uses:
- Python standard library.
- Flask, for the web server and API.

The lexer, parser, semantic analyzer, and interpreter are implemented without external parsing libraries.