import unittest

from sympy import And, Not, Or, symbols

from epistemic import (
    CANPlusTuple,
    parse_canplus_weighted_set_from_string,
)


class TestParseCANPlusWeightedSet(unittest.TestCase):
    def setUp(self):
        self.a, self.b = symbols("a b")
        self.x, self.y, self.z = symbols("x y z")

    def test_empty_set(self):
        parsed = parse_canplus_weighted_set_from_string("{}")

        self.assertEqual(parsed.elements, [])

    def test_simple_set(self):
        parsed = parse_canplus_weighted_set_from_string(
            "{(a & b, 10), (a & ~b, 9), (~a & b, 1)}"
        )
        expected = [
            CANPlusTuple(And(self.a, self.b), 10),
            CANPlusTuple(And(self.a, Not(self.b)), 9),
            CANPlusTuple(And(Not(self.a), self.b), 1),
        ]

        self.assertEqual(len(parsed.elements), len(expected))
        for element in expected:
            self.assertIn(element, parsed.elements)

    def test_true_formula_is_rejected(self):
        with self.assertRaises(ValueError):
            parse_canplus_weighted_set_from_string(
                "{(x & y | z, 5.5), (~x, -2), (True, 0)}"
            )

    def test_complex_formula_and_float_and_negative_weights(self):
        parsed = parse_canplus_weighted_set_from_string(
            "{(x & y | z, 5.5), (~x, -2)}"
        )

        expected = [
            CANPlusTuple(Or(And(self.x, self.y), self.z), 5.5),
            CANPlusTuple(Not(self.x), -2),
        ]
        self.assertEqual(len(parsed.elements), len(expected))
        for element in expected:
            self.assertIn(element, parsed.elements)

    def test_missing_closing_brace_is_rejected(self):
        with self.assertRaises(ValueError):
            parse_canplus_weighted_set_from_string("{(a, 1)")

    def test_missing_weight_is_rejected(self):
        with self.assertRaises(ValueError):
            parse_canplus_weighted_set_from_string("{(a,)}")


if __name__ == "__main__":
    unittest.main()
