"""python benchmark.py  - how each stage scales with program size."""
from interpreter import run


def make_program(n):
    lines = ["define twice(x)", "    give x * 2", "end", "make total = 0"]
    for k in range(n):
        lines.append(f"make v{k} = twice({k}) % 7")
        lines.append(f"when v{k} > 3 and not (v{k} == 5) then")
        lines.append(f"    make total = total + v{k}")
        lines.append("end")
    lines += ["loop i from 1 to 1000", "    make total = total + 1", "end", "show total"]
    return "\n".join(lines)


if __name__ == "__main__":
    print(f"{'blocks':>8} {'chars':>9} {'tokens':>9} {'lex ms':>9} {'parse ms':>9} "
          f"{'sem ms':>9} {'run ms':>9}")
    for n in (500, 1000, 2000, 4000, 8000, 16000):
        src = make_program(n)
        r = run(src, max_steps=10**9)
        assert r["success"], r["errors"]
        t = r["timings_ms"]
        print(f"{n:>8} {len(src):>9} {len(r['tokens']):>9} {t['lexer']:>9.1f} "
              f"{t['parser']:>9.1f} {t['semantic']:>9.1f} {t['runtime']:>9.1f}")