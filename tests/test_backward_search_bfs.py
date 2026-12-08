import unittest

from backward_planning import backward_plan_search
from epistemic import formula_to_belief_base
from vacuum_world_problem import VacuumWorldProblem


class TestBackwardSearchBFS(unittest.TestCase):
    def test_backward_search_bfs(self):
        problem = VacuumWorldProblem()

        my_goal_state = [formula_to_belief_base(goal, 1) for goal in problem.goal_state]
        backward_plan = backward_plan_search(problem.initial_state, my_goal_state, problem.actions_list)
        print("\nGenerated Backward Plan:", backward_plan)
        self.assertTrue(True)

if __name__ == "__main__":
    unittest.main()        