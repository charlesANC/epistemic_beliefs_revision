import unittest

from sympy import symbols
from forward_planning import bfs_plan_search
from vacuum_world_problem import VacuumWorldProblem


Dirt, Loaded, At_1, At_2, At_3 = symbols('Dirt Loaded At_1 At_2 At_3')

class TestForwardSearchBFS(unittest.TestCase):
    def test_forward_search_dfs(self):
        problem = VacuumWorldProblem()
        plan = bfs_plan_search(problem.initial_state,  problem.goal_state, problem.actions_list)

        print("Generated plan:", plan)
        assert plan == ['travel_2_3', 'clean', 'travel_3_2', 'travel_2_1', 'deploy'], f"Unexpected plan: {plan}"
        print("Test passed successfully!")
        self.assertTrue(True)

if __name__ == "__main__":
    unittest.main()        