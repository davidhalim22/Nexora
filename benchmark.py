"""benchmark.py - measure the performance of the Nexora compiler pipeline.

What this file does:
    Generates Nexora programs of different sizes and measures how long
    each compiler stage takes to process them.

Stages measured:
    Lexer     - source text into tokens.
    Parser    - tokens into an Abstract Syntax Tree.
    Semantic  - variable, scope, and type analysis.
    Runtime   - execution of the generated program.

How it works:
    make_program(n) creates a program containing n repeated statement
    groups. The benchmark then runs the program with a high execution
    step limit and prints the timing results for each stage.

Purpose:
    Helps observe how the compiler's processing time changes as the
    size of the source program increases.
"""
from interpreter import run


def make_program(n):
    """Generate a Nexora program containing n repeated statement groups.

    The generated program includes a function, variable declarations,
    conditional statements, arithmetic expressions, and a counting loop.
    This provides a larger input for measuring compiler performance.
    """
    lines = ["define twice(x)", "    give x * 2", "end", "make total = 0"]

    # Add repeated declarations and conditional statements.
    for k in range(n):
        lines.append(f"make v{k} = twice({k}) % 7")
        lines.append(f"when v{k} > 3 and not (v{k} == 5) then")
        lines.append(f"    make total = total + v{k}")
        lines.append("end")

    # Add a loop so the runtime stage also has work to perform.
    lines += ["loop i from 1 to 1000", "    make total = total + 1", "end", "show total"]
    return "\n".join(lines)


if __name__ == "__main__":
    # Display the columns used to compare the benchmark runs.
    print(f"{'blocks':>8} {'chars':>9} {'tokens':>9} {'lex ms':>9} {'parse ms':>9} "
          f"{'sem ms':>9} {'run ms':>9}")

    # Run the benchmark with progressively larger generated programs.
    for n in (500, 1000, 2000, 4000, 8000, 16000):
        src = make_program(n)
        r = run(src, max_steps=10**9)

        # Stop if the generated program fails instead of reporting invalid timings.
        assert r["success"], r["errors"]

        t = r["timings_ms"]

        # Print the source size, token count, and processing time of each stage.
        print(f"{n:>8} {len(src):>9} {len(r['tokens']):>9} {t['lexer']:>9.1f} "
              f"{t['parser']:>9.1f} {t['semantic']:>9.1f} {t['runtime']:>9.1f}")