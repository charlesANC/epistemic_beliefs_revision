
from typing import List, Optional
from sympy.logic.boolalg import Boolean
from epistemic import CANPlusWeightedSet
from collections import deque
from epistemic_action import Action


def is_applicable(state: List[CANPlusWeightedSet], action: Action) -> bool:
    """
    Checks if an action is applicable in the current state (a list of belief bases).
    An action is applicable if every precondition index i is satisfied by the corresponding
    belief base state[i]. Prints debug information about precondition evaluations.
    """
    if len(state) != len(action.preconditions):
        print(f"[Debug {action.name}] Length mismatch: state length {len(state)} vs action preconditions {len(action.preconditions)}")
        return False

    print(f"\n[Debug {action.name}] Checking applicability:")
    all_satisfied = True
    for i, prec in enumerate(action.preconditions):
        satisfied = state[i].models_formula(prec)
        print(f"  Index {i}: Precondition '{prec}' in state '{state[i]}' -> {satisfied}")
        if not satisfied:
            all_satisfied = False

    return all_satisfied

def apply_action(state: List[CANPlusWeightedSet], action: Action) -> List[CANPlusWeightedSet]:
    """
    Applies an action to the current state list coordinate-wise.
    Each coordinate's next state is state[i] + action.post_effects[i] if the effect is not empty.
    """
    new_state = []
    for i in range(len(state)):
        effect = action.post_effects[i]
        if not effect.is_empty():
            new_state.append(state[i] + effect)
        else:
            new_state.append(state[i])
    return new_state

def is_goal_achieved(state: List[CANPlusWeightedSet], goal: List[CANPlusWeightedSet]) -> bool:
    """
    Checks if the goal status (a list of belief bases) is achieved in the current state list.
    For each index i, the state[i] must model all formulas inside goal[i].
    """
    if len(state) != len(goal):
        return False
    return all(belief_base.models_formula(formula) for belief_base, formula in zip(state, goal))

def dfs_plan_search(
    initial_state: List[Boolean],
    goal_state: List[CANPlusWeightedSet],
    actions: List[Action]
) -> Optional[List[str]]:
    """
    Performs a Depth-First Search to find a sequence of action names (a plan)
    that transitions from the initial state list to the goal state list.

    Returns:
        A list of action names (plan) if successful, otherwise None.
    """
    visited = []

    def states_equal(s1: List[CANPlusWeightedSet], s2: List[CANPlusWeightedSet]) -> bool:
        if len(s1) != len(s2):
            return False
        return all(s1[i] == s2[i] for i in range(len(s1)))

    def dfs(current_state: List[CANPlusWeightedSet], path: List[str]) -> Optional[List[str]]:
        if is_goal_achieved(current_state, goal_state):
            return path

        for v_state in visited:
            if states_equal(current_state, v_state):
                return None

        visited.append(current_state)

        for action in actions:
            if is_applicable(current_state, action):
                next_state = apply_action(current_state, action)
                result = dfs(next_state, path + [action.name])
                if result is not None:
                    return result

        visited.pop()
        return None

    return dfs(initial_state, [])

def bfs_plan_search(
    initial_state: List[Boolean],
    goal_state: List[CANPlusWeightedSet],
    actions: List[Action]
) -> Optional[List[str]]:
    """
    Performs a Breadth-First Search to find the shortest sequence of action names
    (a plan) that transitions from the initial state list to the goal state list.

    Returns:
        A list of action names (shortest plan) if successful, otherwise None.
    """
    def states_equal(s1: List[CANPlusWeightedSet], s2: List[CANPlusWeightedSet]) -> bool:
        if len(s1) != len(s2):
            return False
        return all(s1[i] == s2[i] for i in range(len(s1)))

    # Queue elements store tuples of (current_state, path_taken_as_action_names)
    queue = deque([(initial_state, [])])

    # Track visited states to prevent infinite loops
    visited = [initial_state]

    while queue:
        current_state, path = queue.popleft()

        # Check if the goal status is achieved
        if is_goal_achieved(current_state, goal_state):
            return path

        # Explore applicable actions
        for action in actions:
            if is_applicable(current_state, action):
                next_state = apply_action(current_state, action)

                # Check if this state has been visited
                already_visited = False
                for v_state in visited:
                    if states_equal(next_state, v_state):
                        already_visited = True
                        break

                if not already_visited:
                    visited.append(next_state)
                    queue.append((next_state, path + [action.name]))

    return None