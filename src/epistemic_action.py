from typing import List, Union
from sympy.logic.boolalg import Boolean
from epistemic import (
  CANPlusWeightedSet,
  formula_to_belief_base,
  parse_canplus_weighted_set_from_string,
  parse_formula_string,
)

class Action:
  def __init__(self, name: str, preconditions: List[Boolean], post_effects: List[CANPlusWeightedSet]):
    if len(preconditions) != len(post_effects):
      raise ValueError("The list of preconditions and the list of post-effects must have the same length.")
    self.name = name
    self.preconditions = preconditions
    self.post_effects = post_effects

  def preconditions_to_belief_base(self, index: int, weight: Union[int, float]) -> CANPlusWeightedSet:
    """Constructs a weighted belief base containing a single CANPlusTuple from the precondition at the specified index."""
    if index < 0 or index >= len(self.preconditions):
      raise IndexError("Precondition index out of bounds.")
    target_precondition = self.preconditions[index]
    return formula_to_belief_base(target_precondition, weight)

  def __str__(self):
    pre_str = ", ".join(str(p) for p in self.preconditions)
    post_str = ", ".join(str(pe) for pe in self.post_effects)
    return f"Action({self.name}, Preconditions: [{pre_str}], Post-effects: [{post_str}])"

def create_action_from_strings(name: str, preconditions_strs: List[str], post_effects_strs: List[str]) -> Action:
  """Factory function to parse lists of strings and instantiate an Action object with a name."""
  if len(preconditions_strs) != len(post_effects_strs):
    raise ValueError("The lists of preconditions and post-effects must have the same length.")

  parsed_preconditions = [parse_formula_string(p_str) for p_str in preconditions_strs]
  parsed_post_effects = [parse_canplus_weighted_set_from_string(pe_str) for pe_str in post_effects_strs]

  return Action(name, parsed_preconditions, parsed_post_effects)