import unittest

from sympy import Or, symbols

from epistemic import (
    CANPlusTuple,
    CANPlusWeightedSet,
    a_and_b,
    a_and_not_b,
)

class TestCANPlusWeightedSet(unittest.TestCase):
    def setUp(self):
        self.x, self.y, self.z, self.a, self.b, self.c = symbols("x y z a b c")

    def test_init(self):
        empty = CANPlusWeightedSet()
        self.assertEqual(empty.elements, [])

        x_tuple = CANPlusTuple(self.x, 1)
        y_tuple = CANPlusTuple(self.y, 2)
        weighted_set = CANPlusWeightedSet([x_tuple, y_tuple])

        self.assertEqual(len(weighted_set.elements), 2)
        self.assertEqual(weighted_set.elements[0], x_tuple)
        self.assertEqual(weighted_set.elements[1], y_tuple)

    def test_set_elements(self):
        weighted_set = CANPlusWeightedSet()
        x_tuple = CANPlusTuple(self.x, 1)
        y_tuple = CANPlusTuple(self.y, 2)

        weighted_set.set_elements([x_tuple, y_tuple])

        self.assertEqual(weighted_set.elements, [x_tuple, y_tuple])

    def test_add_tuple_to_empty_set(self):
        a_tuple = CANPlusTuple(self.a, 10)

        result = CANPlusWeightedSet() + a_tuple

        self.assertEqual(result.elements, [a_tuple])

    def test_add_tuple_to_non_empty_set(self):
        a_tuple = CANPlusTuple(self.a, 10)
        b_tuple = CANPlusTuple(self.b, 20)
        c_tuple = CANPlusTuple(self.c, 5)

        result = CANPlusWeightedSet([a_tuple, b_tuple]) + c_tuple
        expected = [
            CANPlusTuple(self.a & self.c, 15),
            CANPlusTuple(self.b & self.c, 25),
            CANPlusTuple(self.a & ~self.c, 10),
            CANPlusTuple(self.b & ~self.c, 20),
            CANPlusTuple(self.c & ~(self.a | self.b), 5),
        ]

        self.assertEqual(len(result.elements), len(expected))
        for element in expected:
            self.assertIn(element, result.elements)

    def test_add_empty_weighted_sets(self):
        result = CANPlusWeightedSet() + CANPlusWeightedSet()

        self.assertEqual(result.elements, [])

    def test_add_weighted_set_to_empty_set(self):
        x_tuple = CANPlusTuple(self.x, 1)
        y_tuple = CANPlusTuple(self.y, 2)
        weighted_set = CANPlusWeightedSet([x_tuple, y_tuple])

        result = CANPlusWeightedSet() + weighted_set

        self.assertEqual(result.elements, [x_tuple, y_tuple])

    def test_add_two_non_empty_weighted_sets(self):
        a_set = CANPlusWeightedSet([CANPlusTuple(self.a, 1)])
        b_set = CANPlusWeightedSet([CANPlusTuple(self.b, 2)])

        result = a_set + b_set

        self.assertEqual(len(result.elements), 3)
        self.assertEqual(result.elements[0], CANPlusTuple(self.a & self.b, 3))
        self.assertEqual(result.elements[1], CANPlusTuple(self.a & ~self.b, 1))
        self.assertEqual(result.elements[2], CANPlusTuple(~self.a & self.b, 2))

    def test_add_unsupported_operand(self):
        with self.assertRaises(TypeError):
            CANPlusWeightedSet() + 1

    def test_a_and_b(self):
        result = a_and_b(
            [CANPlusTuple(self.x, 1), CANPlusTuple(self.y, 2)],
            [CANPlusTuple(self.z, 3)],
        )

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0], CANPlusTuple(self.x & self.z, 4))
        self.assertEqual(result[1], CANPlusTuple(self.y & self.z, 5))

    def test_a_and_not_b(self):
        result = a_and_not_b(
            [CANPlusTuple(self.x, 1), CANPlusTuple(self.y, 2)],
            [CANPlusTuple(self.z, 3)],
        )

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0], CANPlusTuple(self.x & ~self.z, 1))
        self.assertEqual(result[1], CANPlusTuple(self.y & ~self.z, 2))

    def test_not_a_and_a_with_empty_left_set(self):
        result = a_and_not_b(
            [CANPlusTuple(self.x, 10)],
            CANPlusWeightedSet().elements,
        )

        self.assertEqual(result, [CANPlusTuple(self.x, 10)])

    def test_not_a_and_a_with_single_existing_element(self):
        result = a_and_not_b(
            [CANPlusTuple(self.y, 10)],
            CANPlusWeightedSet([CANPlusTuple(self.x, 5)]).elements,
        )

        self.assertEqual(result, [CANPlusTuple(self.y & ~self.x, 10)])

    def test_not_a_and_a_with_multiple_existing_elements(self):
        result = a_and_not_b(
            [CANPlusTuple(self.z, 10)],
            CANPlusWeightedSet(
                [CANPlusTuple(self.x, 1), CANPlusTuple(self.y, 2)]
            ).elements,
        )

        expected_formula = self.z & ~(Or(self.x, self.y))
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].formula.simplify(), expected_formula.simplify())
        self.assertEqual(result[0].weight, 10)

    def test_not_a_and_a_unsatisfiable_result(self):
        result = a_and_not_b(
            [CANPlusTuple(self.x, 5)],
            [CANPlusTuple(self.x, 1)],
        )

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].formula, False)
        self.assertEqual(result[0].weight, 5)

    def test_str(self):
        self.assertEqual(str(CANPlusWeightedSet()), "{}")

        weighted_set = CANPlusWeightedSet(
            [CANPlusTuple(self.x, 10), CANPlusTuple(self.y, 20)]
        )
        self.assertIn(
            str(weighted_set),
            ("{(x, 10), (y, 20)}", "{(y, 20), (x, 10)}"),
        )


if __name__ == "__main__":
    unittest.main()
