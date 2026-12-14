
"""test_nexora.py - automated tests for the Nexora compiler and interpreter.

What this file does:
    Verifies that the different stages of the Nexora language implementation
    work correctly, including lexical analysis, parsing, semantic analysis,
    and program execution.

Test groups:
    LexerTests      - token recognition, positions, and lexical errors.
    ParserTests     - grammar validation and Abstract Syntax Tree construction.
    ExecutionTests  - execution of valid programs and expected output.
    SemanticTests   - variable declarations, scopes, functions, and types.
    RuntimeTests    - runtime errors and execution limits.

How it works:
    Each test supplies Nexora source code to the lexer, parser, or run()
    function and checks whether the returned result matches the expectation.

Run:
    python -m unittest discover -v
"""
import unittest

from interpreter import run, Lexer, Parser
from interpreter.errors import LexerError, ParserError


def out(src, **kw):
    """Execute valid Nexora source code and return its program output.

    The helper checks that execution succeeds before returning the output.
    Additional keyword arguments are passed directly to run().
    """
    r = run(src, **kw)
    assert r["success"], r["errors"]
    return r["output"]


def first_error(src, **kw):
    """Execute source code expected to fail and return its first error.

    Used by tests that verify compiler errors, semantic errors, and
    runtime errors.
    """
    r = run(src, **kw)
    assert not r["success"]
    return r["errors"][0]


class LexerTests(unittest.TestCase):
    """Tests for converting Nexora source code into tokens."""

    def types(self, src):
        """Return the token types produced from the supplied source."""
        return [t.type for t in Lexer(src).tokenize()]

    def test_make_statement(self):
        """Check token recognition for a variable declaration."""
        self.assertEqual(self.types("make x = 10"), ["MAKE", "IDENT", "ASSIGN", "NUMBER", "EOF"])

    def test_keywords_are_lowercase_only(self):
        """Check that uppercase keywords are treated as identifiers."""
        self.assertEqual(self.types("MAKE"), ["IDENT", "EOF"])

    def test_power_and_comma(self):
        """Check recognition of the power operator and comma."""
        self.assertEqual(self.types("2 ** 3 , 4"), ["NUMBER", "POW", "NUMBER", "COMMA", "NUMBER", "EOF"])

    def test_star_vs_power(self):
        """Check that multiplication and exponentiation use different tokens."""
        self.assertEqual(self.types("2 * 3"), ["NUMBER", "STAR", "NUMBER", "EOF"])

    def test_two_char_operators(self):
        """Check recognition of comparison operators containing two characters."""
        self.assertEqual(self.types("a <= b != c == d >= e"),
                         ["IDENT", "LTE", "IDENT", "NEQ", "IDENT", "EQ", "IDENT", "GTE", "IDENT", "EOF"])

    def test_yes_no(self):
        """Check that yes and no are recognized as boolean tokens."""
        self.assertEqual(self.types("yes no"), ["YES", "NO", "EOF"])

    def test_float_and_string(self):
        """Check that floating-point numbers and escaped strings are tokenized correctly."""
        toks = Lexer('3.14 "hi\\n"').tokenize()
        self.assertEqual(toks[0].value, 3.14)
        self.assertEqual(toks[1].value, "hi\n")

    def test_comment_skipped_but_slash_kept(self):
        """Check that comments are skipped without affecting division operators."""
        self.assertEqual(self.types("// nothing here"), ["EOF"])
        self.assertEqual(self.types("6 / 3"), ["NUMBER", "SLASH", "NUMBER", "EOF"])

    def test_positions(self):
        """Check that tokens retain their correct source line and column."""
        toks = Lexer("make x\n  show").tokenize()
        show = [t for t in toks if t.type == "SHOW"][0]
        self.assertEqual((show.line, show.column), (2, 3))

    def test_illegal_character(self):
        """Check that an unsupported character raises a lexical error."""
        with self.assertRaises(LexerError):
            Lexer("make x = 5 @").tokenize()

    def test_hash_is_no_longer_a_comment(self):
        """Check that the old hash comment syntax is rejected."""
        with self.assertRaises(LexerError):
            Lexer("# old style comment").tokenize()

    def test_unterminated_string(self):
        """Check that an unfinished string literal raises a lexical error."""
        with self.assertRaises(LexerError):
            Lexer('show "oops').tokenize()

    def test_number_followed_by_letters(self):
        """Check that letters immediately following a number are rejected."""
        with self.assertRaises(LexerError):
            Lexer("make x = 12abc").tokenize()


class ParserTests(unittest.TestCase):
    """Tests for grammar validation and Abstract Syntax Tree construction."""

    def parse(self, src):
        """Tokenize and parse the supplied Nexora source code."""
        return Parser(Lexer(src).tokenize()).parse()

    def expr(self, src):
        """Parse an expression and return its first expression node."""
        return self.parse("show " + src).statements[0].values[0]

    def test_precedence_in_ast(self):
        """Check that multiplication has higher precedence than addition."""
        e = self.expr("3 + 4 * 5")
        self.assertEqual((e.op, e.right.op), ("+", "*"))

    def test_left_associativity(self):
        """Check that subtraction groups from left to right."""
        self.assertEqual(self.expr("10 - 4 - 3").left.op, "-")

    def test_power_is_right_associative(self):
        """Check that exponentiation groups from right to left."""
        e = self.expr("2 ** 3 ** 2")
        self.assertEqual(e.op, "**")
        self.assertEqual(e.right.op, "**")

    def test_unary_minus_binds_looser_than_power(self):
        """Check that exponentiation is evaluated before unary minus."""
        e = self.expr("-2 ** 2")
        self.assertEqual(e.op, "-")
        self.assertEqual(e.operand.op, "**")

    def test_show_multiple_values(self):
        """Check that show statements can contain multiple expressions."""
        self.assertEqual(len(self.parse('show "a", 1, yes').statements[0].values), 3)

    def test_when_chain(self):
        """Check parsing of when, orwhen, and otherwise branches."""
        src = "when yes then\nshow 1\norwhen no then\nshow 2\notherwise\nshow 3\nend"
        w = self.parse(src).statements[0]
        self.assertEqual(len(w.branches), 2)
        self.assertEqual(len(w.else_body), 1)

    def test_define_and_call(self):
        """Check parsing of function definitions and function calls."""
        prog = self.parse("define f(a, b)\ngive a\nend\nf(1, 2)")
        self.assertEqual(prog.statements[0].params, ["a", "b"])
        self.assertEqual(prog.statements[1].call.name, "f")

    def test_loop_with_step(self):
        """Check that a loop can contain an explicit step expression."""
        loop = self.parse("loop i from 1 to 9 step 2\nshow i\nend").statements[0]
        self.assertIsNotNone(loop.step)

    def test_call_inside_expression(self):
        """Check that function calls can appear inside expressions."""
        e = self.expr("f(1) + g()")
        self.assertEqual((e.left.name, e.right.name), ("f", "g"))

    def test_missing_then(self):
        """Check that a conditional without then raises a parser error."""
        with self.assertRaises(ParserError) as ctx:
            self.parse("when yes\nshow 1\nend")
        self.assertIn("'then'", ctx.exception.message)

    def test_missing_end(self):
        """Check that an unfinished block reports its missing end keyword."""
        with self.assertRaises(ParserError) as ctx:
            self.parse("repeat 2 times\nshow 1\n")
        self.assertIn("Missing 'end'", ctx.exception.message)

    def test_missing_times(self):
        """Check that repeat statements require the times keyword."""
        with self.assertRaises(ParserError):
            self.parse("repeat 3\nshow 1\nend")

    def test_missing_to(self):
        """Check that loop statements require an ending bound."""
        with self.assertRaises(ParserError):
            self.parse("loop i from 1\nshow i\nend")

    def test_missing_expression(self):
        """Check that variable declarations require an initializer expression."""
        with self.assertRaises(ParserError):
            self.parse("make x =")

    def test_unbalanced_parenthesis(self):
        """Check that an unmatched opening parenthesis raises a parser error."""
        with self.assertRaises(ParserError):
            self.parse("show (1 + 2")

    def test_stray_otherwise(self):
        """Check that otherwise cannot appear outside a conditional block."""
        with self.assertRaises(ParserError):
            self.parse("otherwise\n")

    def test_bare_name_is_not_a_statement(self):
        """Check that an identifier alone is not a valid statement."""
        with self.assertRaises(ParserError):
            self.parse("x")

    def test_uppercase_keyword_hint(self):
        """Check that uppercase keywords produce a lowercase usage hint."""
        with self.assertRaises(ParserError) as ctx:
            self.parse("SHOW 1")
        self.assertIn("lowercase", ctx.exception.message)

    def test_two_statements_one_line(self):
        """Check that two statements cannot be written without a separator."""
        with self.assertRaises(ParserError):
            self.parse("show 1 show 2")


class ExecutionTests(unittest.TestCase):
    """Tests for executing valid Nexora programs and checking their output."""

    def test_arithmetic_precedence(self):
        """Check arithmetic precedence and the use of parentheses."""
        self.assertEqual(out("show 3 + 4 * 5\nshow (2 + 3) * 4\nshow 10 - 2 * 3 + 1"),
                         ["23", "20", "5"])

    def test_power(self):
        """Check exponentiation, associativity, and negative exponents."""
        self.assertEqual(out("show 2 ** 10\nshow 2 ** 3 ** 2\nshow -2 ** 2\nshow 2 ** -1"),
                         ["1024", "512", "-4", "0.5"])

    def test_division(self):
        """Check division and modulo operations."""
        self.assertEqual(out("show 10 / 4\nshow 10 / 5\nshow 7 % 3"), ["2.5", "2", "1"])

    def test_show_joins_with_spaces(self):
        """Check that multiple show values are joined with spaces."""
        self.assertEqual(out('make n = "Nexora"\nshow "Hi", n, 1, yes'), ["Hi Nexora 1 yes"])

    def test_string_concat(self):
        """Check concatenation of strings and numeric values."""
        self.assertEqual(out('show "n=" + 5 + "!"'), ["n=5!"])

    def test_boolean_logic(self):
        """Check boolean operators and their evaluation precedence."""
        self.assertEqual(out("show yes or no and no\nshow not no"), ["yes", "yes"])

    def test_when_orwhen_otherwise(self):
        """Check execution of a conditional chain."""
        src = ("make s = 72\nwhen s >= 90 then\nshow \"A\"\norwhen s >= 70 then\nshow \"B\"\n"
               "otherwise\nshow \"C\"\nend")
        self.assertEqual(out(src), ["B"])

    def test_otherwise_branch(self):
        """Check that otherwise executes when no condition matches."""
        self.assertEqual(out('when 1 > 2 then\nshow "x"\notherwise\nshow "y"\nend'), ["y"])

    def test_repeat(self):
        """Check that repeat executes its body the requested number of times."""
        self.assertEqual(out("repeat 3 times\nshow \"hi\"\nend"), ["hi", "hi", "hi"])

    def test_repeat_zero_times(self):
        """Check that a repeat block executes zero times when its count is zero."""
        self.assertEqual(out("repeat 0 times\nshow 1\nend\nshow 2"), ["2"])

    def test_loop_inclusive_and_step(self):
        """Check inclusive loop bounds and custom step values."""
        self.assertEqual(out("loop i from 2 to 10 step 3\nshow i\nend"), ["2", "5", "8"])

    def test_loop_counts_down(self):
        """Check that loops support negative step values."""
        self.assertEqual(out("loop i from 3 to 1 step -1\nshow i\nend"), ["3", "2", "1"])

    def test_loop_variable_stays_after_loop(self):
        """Check that the loop variable remains available after the loop."""
        self.assertEqual(out("loop i from 1 to 3\nmake x = i\nend\nshow i"), ["3"])

    def test_while(self):
        """Check repeated execution of a while loop."""
        self.assertEqual(out("make i = 1\nwhile i <= 3\nshow i\nmake i = i + 1\nend"), ["1", "2", "3"])

    def test_function_call(self):
        """Check function definition, return values, and function calls."""
        self.assertEqual(out("define sq(n)\ngive n ** 2\nend\nshow sq(7)"), ["49"])

    def test_function_calls_function(self):
        """Check that one function can call another function."""
        src = "define a(n)\ngive n + 1\nend\ndefine b(n)\ngive a(n) * 2\nend\nshow b(4)"
        self.assertEqual(out(src), ["10"])

    def test_call_before_definition(self):
        """Check that functions can be called before their definitions."""
        self.assertEqual(out("show later(2)\ndefine later(n)\ngive n * 3\nend"), ["6"])

    def test_recursion(self):
        """Check recursive function execution."""
        src = ("define fact(n)\nwhen n <= 1 then\ngive 1\nend\ngive n * fact(n - 1)\nend\n"
               "show fact(10)")
        self.assertEqual(out(src), ["3628800"])

    def test_call_statement_ignores_result(self):
        """Check that function calls used as statements ignore return values."""
        self.assertEqual(out('define hi()\nshow "hi"\nend\nhi()\nhi()'), ["hi", "hi"])

    def test_give_stops_the_function(self):
        """Check that give immediately stops function execution."""
        src = "define f()\ngive 1\nshow \"never\"\nend\nshow f()"
        self.assertEqual(out(src), ["1"])

    def test_function_locals_do_not_leak(self):
        """Check that function-local variables do not leak into other scopes."""
        src = "define f()\nmake inner = 5\ngive inner\nend\nshow f()\nmake inner = 9\nshow inner"
        self.assertEqual(out(src), ["5", "9"])

    def test_examples_run(self):
        """Check that the supplied example programs execute successfully."""
        self.assertEqual(out(open("examples/showcase.nex").read())[0], "Sum of squares: 55")
        self.assertEqual(out(open("examples/factorial.nex").read())[-1], "6 ! = 720")
        self.assertEqual(out(open("examples/fizzbuzz.nex").read())[14], "FizzBuzz")


class SemanticTests(unittest.TestCase):
    """Tests for variable declarations, scopes, functions, and type checking."""

    def msg(self, src):
        """Return the message from the first semantic or compiler error."""
        return first_error(src)["message"]

    def test_undeclared_variable(self):
        """Check that using an undeclared variable is rejected."""
        self.assertIn("Undeclared", self.msg("show ghost"))

    def test_type_mismatch_operator(self):
        """Check that operators reject incompatible operand types."""
        self.assertIn("cannot be applied", self.msg("show yes + 1"))

    def test_condition_must_be_boolean(self):
        """Check that conditional expressions must have boolean types."""
        self.assertIn("must be boolean", self.msg("when 1 + 1 then\nshow 1\nend"))

    def test_while_condition_must_be_boolean(self):
        """Check that while conditions must have boolean types."""
        self.assertIn("must be boolean", self.msg("while 5\nshow 1\nend"))

    def test_reassign_different_type(self):
        """Check that a variable cannot be reassigned with a different type."""
        self.assertIn("Type mismatch", self.msg('make x = 1\nmake x = "s"'))

    def test_loop_bounds_must_be_numbers(self):
        """Check that loop bounds must be numeric expressions."""
        self.assertIn("loop stop", self.msg('loop i from 1 to "a"\nshow i\nend'))

    def test_repeat_needs_number(self):
        """Check that repeat counts must be numeric."""
        self.assertIn("number of times", self.msg('repeat "a" times\nshow 1\nend'))

    def test_function_cannot_see_globals(self):
        """Check that functions cannot directly access global variables."""
        msg = self.msg("make g = 1\ndefine f()\ngive g\nend\nshow f()")
        self.assertIn("pass it as a parameter", msg)

    def test_wrong_argument_count(self):
        """Check that function calls require the correct number of arguments."""
        self.assertIn("expects 2 argument", self.msg("define f(a, b)\ngive a\nend\nshow f(1)"))

    def test_unknown_function(self):
        """Check that calls to undeclared functions are rejected."""
        self.assertIn("Unknown function", self.msg("show nope(1)"))

    def test_duplicate_function(self):
        """Check that duplicate function definitions are rejected."""
        self.assertIn("already defined", self.msg("define f()\ngive 1\nend\ndefine f()\ngive 2\nend"))

    def test_duplicate_parameter(self):
        """Check that function parameters must have unique names."""
        self.assertIn("Duplicate parameter", self.msg("define f(a, a)\ngive a\nend"))

    def test_give_outside_function(self):
        """Check that give cannot be used outside a function."""
        self.assertIn("inside a function", self.msg("give 1"))

    def test_nested_define_rejected(self):
        """Check that function definitions must appear at the top level."""
        self.assertIn("top level", self.msg("when yes then\ndefine f()\ngive 1\nend\nend"))

    def test_function_without_give_in_expression(self):
        """Check that functions without return values cannot be used as expressions."""
        self.assertIn("never gives a value",
                      self.msg("define f()\nshow 1\nend\nf()\nshow f() + 1"))

    def test_multiple_errors_reported(self):
        """Check that multiple semantic errors can be reported together."""
        self.assertEqual(len(run("show a\nshow b")["errors"]), 2)

    def test_semantic_error_stops_execution(self):
        """Check that semantic errors prevent runtime execution."""
        r = run("show 1\nshow ghost")
        self.assertEqual(r["output"], [])
        self.assertEqual(r["stages"]["runtime"], "skipped")

    def test_annotated_ast(self):
        """Check that semantic analysis adds type information to the AST."""
        r = run("show 1 + 2")
        self.assertEqual(r["ast"]["statements"][0]["values"][0]["type"], "number")

    def test_symbol_and_function_tables(self):
        """Check that symbol and function tables contain the expected information."""
        r = run('make a = 1\nmake b = "x"\ndefine isPos(n)\ngive n > 0\nend')
        self.assertEqual(r["symbols"], {"a": "number", "b": "string"})
        self.assertEqual(r["functions"]["isPos"], {"params": ["n"], "returns": "boolean"})

    def test_return_type_inferred(self):
        """Check that a function's return type is inferred from its expression."""
        r = run("define sq(n)\ngive n ** 2\nend")
        self.assertEqual(r["functions"]["sq"]["returns"], "number")


class RuntimeTests(unittest.TestCase):
    """Tests for runtime errors, value validation, and execution limits."""

    def test_division_by_zero(self):
        """Check that division by zero produces a runtime error."""
        e = first_error("make z = 0\nshow 1 / z")
        self.assertEqual(e["stage"], "runtime")
        self.assertIn("Division by zero", e["message"])

    def test_output_kept_before_runtime_error(self):
        """Check that output produced before a runtime error is preserved."""
        r = run('show "a"\nshow 1 % 0')
        self.assertEqual(r["output"], ["a"])

    def test_runtime_type_check_for_any(self):
        """Check runtime type validation when function parameter types are unknown."""
        e = first_error('define f(a, b)\ngive a - b\nend\nshow f("x", 1)')
        self.assertEqual(e["stage"], "runtime")
        self.assertIn("needs two numbers", e["message"])

    def test_runtime_condition_check_for_any(self):
        """Check runtime validation of conditions with unknown parameter types."""
        e = first_error("define f(a)\nwhen a then\ngive 1\nend\ngive 2\nend\nshow f(5)")
        self.assertIn("yes or no", e["message"])

    def test_infinite_loop_guard(self):
        """Check that the execution step limit prevents infinite loops."""
        self.assertIn("Execution limit", first_error("while yes\nend", max_steps=1000)["message"])

    def test_infinite_recursion_guard(self):
        """Check that the call depth limit prevents infinite recursion."""
        e = first_error("define f(n)\ngive f(n + 1)\nend\nshow f(0)")
        self.assertIn("Call depth limit", e["message"])

    def test_function_that_gives_nothing_at_runtime(self):
        """Check that a function returning no value raises a runtime error when used as an expression."""
        e = first_error("define f(a)\nwhen a > 0 then\ngive 1\nend\nend\nshow f(0) + 1")
        self.assertIn("did not give a value", e["message"])

    def test_loop_step_zero(self):
        """Check that a loop rejects a step value of zero."""
        self.assertIn("step cannot be 0", first_error("loop i from 1 to 5 step 0\nshow i\nend")["message"])

    def test_repeat_fraction(self):
        """Check that repeat counts must be whole numbers."""
        self.assertIn("whole number", first_error("repeat 2.5 times\nshow 1\nend")["message"])

    def test_huge_exponent_guard(self):
        """Check that excessively large exponentiation is rejected."""
        self.assertIn("Exponent too large", first_error("show 9 ** 9 ** 9")["message"])

    def test_negative_base_fractional_power(self):
        """Check that fractional powers of negative numbers are rejected."""
        self.assertIn("fractional", first_error("show (0 - 8) ** 0.5")["message"])

    def test_zero_to_negative_power(self):
        """Check that zero raised to a negative power produces a division error."""
        self.assertIn("Division by zero", first_error("show 0 ** -1")["message"])


if __name__ == "__main__":
    unittest.main()