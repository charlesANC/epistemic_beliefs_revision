
from sympy.logic.boolalg import And, Not, Boolean 
from sympy import symbols
from epistemic import formula_to_belief_base, parse_formula_string
from epistemic_action import create_action_from_strings, Action


Dirt, Loaded, At_1, At_2, At_3 = symbols('Dirt Loaded At_1 At_2 At_3')

initial_state = [
    formula_to_belief_base(Dirt, 1),
    formula_to_belief_base(~Loaded, 1),
    formula_to_belief_base(~At_1 & At_2 & ~At_3, 1)
]

# Define the goal state as a list of weighted belief bases using formula_to_belief_base
goal_state = [
    parse_formula_string("~Dirt"),
    parse_formula_string("~Loaded"),
    parse_formula_string("")
]

# Put all available belief bases together
belief_bases_list = [
    formula_to_belief_base(~Dirt, 1),
    formula_to_belief_base(~Loaded, 1),
    # CANPlusWeightedSet([])  # Empty requirements
    formula_to_belief_base(At_1 & ~At_2 & ~At_3, 1)
]

Action_clean = create_action_from_strings("clean", ["Dirt", "~Loaded", "~At_1 & ~At_2 & At_3"], ["{(Dirt, -1), (~Dirt, 1)}", "{(Loaded, 1), (~Loaded, -1)}", "{}"])
Action_deploy = create_action_from_strings("deploy", ["", "Loaded", "At_1 & ~At_2 & ~At_3"], ["{}", "{(Loaded, -1), (~Loaded, 1)}", "{}"])

Action_travel_2_3 = create_action_from_strings("travel_2_3", ["", "", "~At_1 & At_2 & ~At_3"], ["{}", "{}", "{(~At_1 & At_2 & ~At_3, -1), (~At_1 & ~At_2 & At_3, 1)}"])
Action_travel_2_1 = create_action_from_strings("travel_2_1", ["", "", "~At_1 & At_2 & ~At_3"], ["{}", "{}", "{(~At_1 & At_2 & ~At_3, -1), (At_1 & ~At_2 & ~At_3, 1)}"])
Action_travel_1_2 = create_action_from_strings("travel_1_2", ["", "", "At_1 & ~At_2 & ~At_3"], ["{}", "{}", "{(At_1 & ~At_2 & ~At_3, -1), (~At_1 & At_2 & ~At_3, 1)}"])
Action_travel_3_2 = create_action_from_strings("travel_3_2", ["", "", "~At_1 & ~At_2 & At_3"], ["{}", "{}", "{(~At_1 & ~At_2 & At_3, -1), (~At_1 & At_2 & ~At_3, 1)}"])

# Put all available actions together
actions_list = [
    Action_clean,
    Action_deploy,
    Action_travel_2_3,
    Action_travel_2_1,
    Action_travel_1_2,
    Action_travel_3_2
]

class VacuumWorldProblem:
    def __init__(self):
        self.initial_state = initial_state
        self.goal_state = goal_state
        self.actions_list = actions_list
        self.belief_bases_list = belief_bases_list