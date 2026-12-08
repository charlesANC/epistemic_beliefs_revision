from __future__ import annotations
import re
from ast import Set
from functools import reduce
from typing import List, Union

from sympy import S
from sympy.core.numbers import Number
from sympy.logic.boolalg import And, Boolean, Not, Or, Xor
from sympy.logic.inference import satisfiable
from sympy.parsing.sympy_parser import parse_expr, standard_transformations


# ========================================================================
# Basic CAN++ element
#
# Note: This object is not hashable under general satisfability. It will
# be hashable only if some restriction to the formula form is assumed.
# For example, if formula is always in DNF or CNF, so the simplify method
# would result the same for two different but equivalent formulas.
#
# This is a problem that I wouldn't make my mind yet.
# ========================================================================
class CANPlusTuple:
  def __init__(self, formula : Boolean, weight: Number):
    self.formula = formula.simplify()
    self.weight = weight

  def and_A(self, input: CANPlusTuple) -> CANPlusTuple:
    new_formula = self.formula & input.formula
    new_weight = self.weight + input.weight
    return CANPlusTuple(new_formula, new_weight)

  def models_formula(self, other: Boolean) -> bool:
    return satisfiable(self.formula & ~other) == False

  def models(self, other: CANPlusTuple) -> bool:
    return self.models_formula(other.formula)

  def is_satisfiable(self) -> bool:
    return satisfiable(self.formula) != False

  def are_formulas_equivalent(self, other: CANPlusTuple) -> bool:
    return not satisfiable(Xor(self.formula, other.formula))

  def are_weights_equivalent(self, other) -> bool:
    return self.weight == other.weight

  def __add__(self, other: CANPlusTuple) -> CANPlusTuple:
    return self.and_A(other)

  def __neg__(self) -> CANPlusTuple:
    return CANPlusTuple(self.formula, -self.weight)

  def __sub__(self, other: 'CANPlusTuple') -> CANPlusTuple:
    return self + (- other)

  def __eq__(self, other: CANPlusTuple) -> bool:
    return self.are_formulas_equivalent(other) and self.are_weights_equivalent(other)

  def is_valid(self) -> bool:
    return self.formula != False and self.formula != True and self.weight != 0

  def __str__(self):
    return f'({self.formula}, {self.weight})'

# =============================================
# Function that returns the union of sets of CANPlusTuple
# =============================================
def union(*weighted_sets: List[CANPlusTuple]):
  result_set = []
  for ws in weighted_sets:
    for t in ws:
      if t.is_valid() and t not in result_set:
        result_set.append(t)

  return result_set

# =============================================
# Returns the intersection of two sets of weighted tuples
# =============================================
def a_and_b(a: List[CANPlusTuple], b: List[CANPlusTuple]) -> List[CANPlusTuple]:
  return [x + y for x in a for y in b]

# =============================================
#  Returns the intersection of a and not b, two sets of weighted tuples
# =============================================
def a_and_not_b(a: List[CANPlusTuple], b: List[CANPlusTuple]) -> List[CANPlusTuple]:
  if not a:
    return []

  if not b:
    return a[:]

  all_models_b = reduce(Or, [y.formula for y in b])
  return [CANPlusTuple(x.formula & ~all_models_b, x.weight) for x in a]

def a_plus_b(a: List[CANPlusTuple], b: List[CANPlusTuple]) -> List[CANPlusTuple]:
  a_and_b_set = a_and_b(a, b)
  a_and_not_b_set = a_and_not_b(a, b)
  b_and_not_a_set = a_and_not_b(b, a)
  return union(a_and_b_set, a_and_not_b_set, b_and_not_a_set)

# ===================================================================
# Epistemic SET
# ===================================================================

class CANPlusWeightedSet:
  def __init__(self, elements: List[CANPlusTuple] = []):
    self.elements = elements

  def __set_elements(self, new_elements: List[CANPlusTuple]):
    self.elements = new_elements

  def set_elements(self, new_elements: List[CANPlusTuple]):
    self.__set_elements(new_elements)

  def is_empty(self) -> bool:
    return len(self.elements) == 0

  def __eq__(self, other) -> bool:
    if len(self.elements) != len(other.elements):
      return False

    for x in self.elements:
      if x not in other.elements:
        return False

    return True

  def __add__(self, other) -> CANPlusWeightedSet:
    if isinstance(other, CANPlusTuple):
      return CANPlusWeightedSet(a_plus_b(self.elements, [other]))
    elif isinstance(other, CANPlusWeightedSet):
      return CANPlusWeightedSet(a_plus_b(self.elements, other.elements))
    else:
      raise TypeError(f"Unsupported operand type(s) for +: 'CANPlusWeightedSet' and '{type(other)}'")

  def __neg__(self) -> CANPlusWeightedSet:
    return CANPlusWeightedSet([-x for x in self.elements])

  def __sub__(self, other) -> CANPlusWeightedSet:
    return self + (- other)

  def __str__(self):
    rtrn = '{'
    rtrn += ', '.join(map(str, self.elements))
    rtrn += '}'
    return rtrn

  def atoms(self):
    symbols = set()
    for t in self.elements:
      symbols = symbols | t.formula.atoms()
    return symbols

  def weight(self, formula: Boolean):
    return max([x.weight for x in self.elements if x.models_formula(formula)], default=0)

  def stratus(self, formula: Boolean):
    """For each CANPlusTuple verify if it models the parameter formula and return the maximum weight among all weighted formulas that models the parameter."""
    return max([x.weight for x in self.elements if x.models_formula(formula)], default=0)

  def models_formula(self, formula: Boolean) -> bool:
    """Returns True if stratus(formula) > stratus(~formula)."""
    return self.stratus(formula) > self.stratus(~formula)

  def belief_set(self) -> List[Boolean]:
    my_beliefs = []
    atoms = self.atoms()
    for atom in atoms:
      if self.models_formula(atom):
        my_beliefs.append(atom)
      elif self.models_formula(Not(atom)):
        my_beliefs.append(Not(atom))
    return And(*my_beliefs)

  def atoms_weights(self):
    return {(x, self.weight(x)) for x in self.atoms()}

#=============================================================
# Helper method that creates a weighted belief set from a string
#=============================================================

def parse_canplus_weighted_set_from_string(input_str: str) -> 'CANPlusWeightedSet':
    """
    Parses a string representation of a CANPlusWeightedSet into a CANPlusWeightedSet object.

    Args:
        input_str: The string representation of the CANPlusWeightedSet,
                   e.g., "{(a & b, 10), (a & ~b, 9), (~a & b, 1)}" (using & for AND)

    Returns:
        A CANPlusWeightedSet object.

    Raises:
        ValueError: If the input string format is invalid or formulas cannot be parsed,
                    or if a formula simplifies to True or False.
    """
    input_str = input_str.strip()

    if input_str == "{}":
        return CANPlusWeightedSet([])

    if not (input_str.startswith('{') and input_str.endswith('}')):
        raise ValueError("Input string must be enclosed in curly braces, e.g., '{...}'")

    # Remove outer braces
    content_str = input_str[1:-1].strip()

    # Regex to find individual (formula, weight) tuples
    # It uses non-greedy matching for the formula to correctly handle commas inside formulas
    # and also ensures it captures potentially negative or floating-point weights.
    tuple_pattern = r"\((.*?)\s*,\s*(\-?\d+(?:\.\d+)?)\)"

    matches = re.findall(tuple_pattern, content_str)

    if not matches and content_str:
        raise ValueError(f"No valid tuples found in content: '{content_str}'. Check format.")

    elements: List[CANPlusTuple] = []

    # Local dictionary for parse_expr
    # SymPy's parse_expr will create symbols for undefined variables automatically.
    local_dict = {
        'Or': Or,
        'And': And,
        'Not': Not,
        'True': S.true,
        'False': S.false
    }

    for formula_str, weight_str in matches:
        formula_str = formula_str.strip()
        weight_str = weight_str.strip()

        try:
            # Parse the expression first
            parsed_formula = parse_expr(
                formula_str,
                local_dict=local_dict,
                transformations=standard_transformations,
                evaluate=True # Evaluate True to simplify expressions where possible
            )

            # Apply simplify if it's not S.true or S.false
            if parsed_formula == S.true or parsed_formula == S.false:
                raise ValueError(f"Formula '{formula_str}' resolves to a boolean constant (True/False) which is not admitted.")
            else:
                formula = parsed_formula # Explicitly simplify the formula

        except ValueError as ve: # Catch the ValueError specifically from our check
            raise ve
        except Exception as e:
            raise ValueError(f"Error parsing formula '{formula_str}': {e}")

        try:
            # Try to convert to int first, then float if int fails
            weight = int(weight_str)
        except ValueError:
            weight = float(weight_str)

        elements.append(CANPlusTuple(formula, weight))

    return CANPlusWeightedSet(elements)

def formula_to_belief_base(formula: Boolean, weight: Union[int, float]) -> CANPlusWeightedSet:
  """Constructs a weighted belief base containing a single CANPlusTuple from a given formula and weight."""
  if formula == S.true or formula == S.false or formula == "":
    return CANPlusWeightedSet([])
  return CANPlusWeightedSet([CANPlusTuple(formula, weight)])

def parse_formula_string(formula_str: str) -> Boolean:
  """Parses a single string representing a logical formula into a SymPy Boolean."""
  stripped = formula_str.strip()
  if stripped == "":
    return S.true

  local_dict = {
      'Or': Or,
      'And': And,
      'Not': Not,
      'True': S.true,
      'False': S.false
  }

  parsed_formula = parse_expr(
      stripped,
      local_dict=local_dict,
      transformations=standard_transformations,
      evaluate=True
  )

  if parsed_formula == S.true or parsed_formula == S.false:
    raise ValueError("Precondition resolves to a boolean constant which is not admitted (except for empty strings representing True).")

  return parsed_formula