import unittest

from sympy import symbols

from epistemic import CANPlusTuple


x, y, z = symbols("x y z")


class TestCANPlusTuple(unittest.TestCase):
    def test_init(self):
        result = CANPlusTuple(x, 10)

        self.assertEqual(result.formula, x)
        self.assertEqual(result.weight, 10)

    def test_and_a(self):
        result = CANPlusTuple(x, 5).and_A(CANPlusTuple(y, 3))
        self.assertEqual(result.formula, x & y)
        self.assertEqual(result.weight, 8)

        unsatisfiable = CANPlusTuple(x, 1).and_A(CANPlusTuple(~x, 2))
        self.assertEqual(unsatisfiable.formula, False)
        self.assertEqual(unsatisfiable.weight, 3)

        complex_result = CANPlusTuple(x | y, 1).and_A(CANPlusTuple(~x & z, 2))
        self.assertEqual(complex_result.formula, y & ~x & z)
        self.assertEqual(complex_result.weight, 3)

    def test_is_satisfiable(self):
        self.assertTrue(CANPlusTuple(x & y, 1).is_satisfiable())
        self.assertFalse(CANPlusTuple(x & ~x, 1).is_satisfiable())

    def test_are_formulas_equivalent(self):
        self.assertTrue(
            CANPlusTuple(x & y, 1).are_formulas_equivalent(CANPlusTuple(y & x, 2))
        )
        self.assertFalse(
            CANPlusTuple(x, 1).are_formulas_equivalent(CANPlusTuple(y, 2))
        )
        self.assertTrue(
            CANPlusTuple(~(x & y), 1).are_formulas_equivalent(
                CANPlusTuple(~x | ~y, 2)
            )
        )

    def test_are_weights_equivalent(self):
        self.assertTrue(
            CANPlusTuple(x, 5).are_weights_equivalent(CANPlusTuple(y, 5))
        )
        self.assertFalse(
            CANPlusTuple(x, 5).are_weights_equivalent(CANPlusTuple(y, 10))
        )

    def test_negation(self):
        positive = -CANPlusTuple(x, 10)
        self.assertEqual(positive.formula, x)
        self.assertEqual(positive.weight, -10)

        negative = -CANPlusTuple(y, -5)
        self.assertEqual(negative.formula, y)
        self.assertEqual(negative.weight, 5)

    def test_addition(self):
        result = CANPlusTuple(x, 10) + CANPlusTuple(y, 20)
        self.assertEqual(result.formula, x & y)
        self.assertEqual(result.weight, 30)

        complex_result = CANPlusTuple(x | y, 5) + CANPlusTuple(~x & z, 7)
        self.assertEqual(complex_result.formula, y & ~x & z)
        self.assertEqual(complex_result.weight, 12)

    def test_subtraction(self):
        result = CANPlusTuple(x, 10) - CANPlusTuple(y, 20)
        self.assertEqual(result.formula, x & y)
        self.assertEqual(result.weight, -10)

        complex_result = CANPlusTuple(x | y, 10) - CANPlusTuple(~x & z, 5)
        self.assertEqual(complex_result.formula, y & ~x & z)
        self.assertEqual(complex_result.weight, 5)

    def test_equality(self):
        self.assertEqual(CANPlusTuple(x & y, 5), CANPlusTuple(y & x, 5))
        self.assertNotEqual(CANPlusTuple(x, 5), CANPlusTuple(y, 5))
        self.assertNotEqual(CANPlusTuple(x, 5), CANPlusTuple(x, 10))
        self.assertNotEqual(CANPlusTuple(x, 5), CANPlusTuple(y, 10))

    def test_string_representation(self):
        self.assertEqual(str(CANPlusTuple(x & y, 10)), "(x & y, 10)")
        self.assertEqual(str(CANPlusTuple(~x, 1)), "(~x, 1)")


if __name__ == "__main__":
    unittest.main()
