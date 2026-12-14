
"""benchmark.py - benchmark the performance of the Nexora compiler.

What this file does:
    Measures how long the different stages of the Nexora compiler pipeline
    take to process programs of increasing sizes.

Stages measured:
    Lexer     - converts source code into tokens.
    Parser    - converts tokens into an Abstract Syntax Tree.
    Semantic  - performs semantic analysis and type checking.
    Runtime   - executes the generated program.

How it works:
    make_program() generates a Nexora program containing a specified
    number of repeated statement groups. Each generated program is then
    passed to run(), and the timing information is displayed.

Purpose:
    Provides a simple way to observe how compiler performance changes
    as the size of the source program increases.
"""
from interpreter import run


def make_program(n):
    """Generate a Nexora program containing n repeated statement groups.

    The generated source includes function definitions, variable
    declarations, conditional statements, arithmetic expressions,
    and a counting loop.
    """
    lines = ["define twice(x)", "    give x * 2", "end", "make total = 0"]

    # Add repeated declarations and conditional statements.
    for k in range(n):
        lines.append(f"make v{k} = twice({k}) % 7")
        lines.append(f"when v{k} > 3 and not (v{k} == 5) then")
        lines.append(f"    make total = total + v{k}")
        lines.append("end")

    # Add a loop to provide additional runtime work.
    lines += ["loop i from 1 to 1000", "    make total = total + 1", "end", "show total"]
    return "\n".join(lines)


if __name__ == "__main__":
    # Display the benchmark results in a column-based format.
    print(f"{'blocks':>8} {'chars':>9} {'tokens':>9} {'lex ms':>9} {'parse ms':>9} "
          f"{'sem ms':>9} {'run ms':>9}")

    # Test progressively larger generated programs.
    for n in (500, 1000, 2000, 4000, 8000, 16000):
        src = make_program(n)
        r = run(src, max_steps=10**9)

        # Stop the benchmark if compilation or execution fails.
        assert r["success"], r["errors"]

        # Retrieve the timing information for each compiler stage.
        t = r["timings_ms"]

        # Print source size, token count, and execution timings.
        print(f"{n:>8} {len(src):>9} {len(r['tokens']):>9} {t['lexer']:>9.1f} "
              f"{t['parser']:>9.1f} {t['semantic']:>9.1f} {t['runtime']:>9.1f}")