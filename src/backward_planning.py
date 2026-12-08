from typing import List, Optional
from sympy import symbols
from sympy.logic.boolalg import Boolean, Not
from sympy.logic.inference import satisfiable
from epistemic import CANPlusWeightedSet
from epistemic_action import Action

def goal_to_objectives(current_goal: Boolean) -> List[Boolean]:
  objects = satisfiable(current_goal)
  return list(obj[0] if obj[1] else Not(obj[0]) for obj in objects.items())

def my_is_regressible(current_goal: List[Boolean], action: Action) -> bool:
  if len(current_goal) != len(action.post_effects):
      return False

  objectives = [goal_to_objectives(goal) for goal in current_goal]

  def at_least_one_positive(objectives: List[List[Boolean]], action: Action) -> bool:
      for i in range(len(objectives)):
          if any(action.post_effects[i].models_formula(obj) for obj in objectives[i]):
              return True
      return False

  def not_even_one_negative(objectives: List[List[Boolean]], action: Action) -> bool:
      for i in range(len(objectives)):
          if any(action.post_effects[i].models_formula(Not(obj)) for obj in objectives[i]):
              return  False
      return True

  return at_least_one_positive(objectives, action) and not_even_one_negative(objectives, action)

def preconditions_apply_when_no_effect(current_goal: List[CANPlusWeightedSet], action: Action):
  for i in range(len(action.post_effects)):
    if action.post_effects[i].is_empty():
      return current_goal[i].models_formula(action.preconditions[i])
  return True

def is_regressible(current_goal: List[CANPlusWeightedSet], action: Action) -> bool:
  return preconditions_apply_when_no_effect(current_goal, action) & my_is_regressible([goal.belief_set() for goal in current_goal], action)

def my_regress_state(current_goal: List[CANPlusWeightedSet], action: Action) -> List[CANPlusWeightedSet]:
  regressed = []

  for i in range(len(current_goal)):
    goal_base = current_goal[i]
    preconds = action.preconditions_to_belief_base(i, 1)
    effects = action.post_effects[i]
    new_goal = (goal_base - effects) + preconds
    regressed.append(new_goal)

  return regressed

def is_goal_achieved(state: List[CANPlusWeightedSet], goal: List[CANPlusWeightedSet]) -> bool:
  """
  Checks if the goal status (a list of belief bases) is achieved in the current state list.
  For each index i, the state[i] must model all formulas inside goal[i].
  """
  goal_formulas = [g.belief_set() for g in goal]
  if len(state) != len(goal):
      return False
  return all(belief_base.models_formula(formula) for belief_base, formula in zip(state, goal_formulas))

def is_initial_consistent_with_goal(initial: List[CANPlusWeightedSet], goal: List[CANPlusWeightedSet]) -> bool:
    return is_goal_achieved(initial, goal)

def backward_plan_search(initial_state: List[CANPlusWeightedSet], goal_state: List[CANPlusWeightedSet], actions: List[Action]) -> Optional[List[str]]:
    visited = []

    # Atomic formulas we want to check modeling equivalence for
    Dirt, Loaded, At_1, At_2, At_3 = symbols('Dirt Loaded At_1 At_2 At_3')
    atoms_to_check = [Dirt, Loaded, At_1, At_2, At_3]

    def states_equal(s1: List[CANPlusWeightedSet], s2: List[CANPlusWeightedSet]) -> bool:
        if len(s1) != len(s2):
            return False
        # Instead of comparing strict weights, check if they model the exact same propositional formulas
        for i in range(len(s1)):
            for atom in atoms_to_check:
                if s1[i].models_formula(atom) != s2[i].models_formula(atom):
                    return False
                if s1[i].models_formula(~atom) != s2[i].models_formula(~atom):
                    return False
        return True

    def search_back(current_goal: List[CANPlusWeightedSet], path: List[str], depth: int = 0) -> Optional[List[str]]:
        if depth >= 20:
          return None

        indent = "  " * depth
        print(f"{indent}[Backward Search Depth {depth}] Current sub-goal:")

        for idx, g in enumerate(current_goal):
            print(f"{indent}  Coord {idx}: {g}")

        if is_initial_consistent_with_goal(initial_state, current_goal):
            print(f"{indent}** SUCCESS ** Initial state is consistent with current sub-goal!")
            return path

        print(f"Not reached yet... lets search for cycles...")

        for v_state in visited:
            if states_equal(current_goal, v_state):
                print(f"{indent}* Cycle detected! This sub-goal matches a visited state by modeling-equivalence. Backtracking.")
                return None

        visited.append(current_goal)

        for action in actions:
            if is_regressible(current_goal, action):
                print(f"{indent}Regressing action '{action.name}'...")
                next_goal = my_regress_state(current_goal, action)
                result = search_back(next_goal, [action.name] + path, depth + 1)
                if result is not None:
                    return result
            else:
                print(f"{indent}Action '{action.name}' is NOT regressible.")

        visited.pop()
        return None

    return search_back(goal_state, [])